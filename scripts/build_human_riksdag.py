"""Bygg det mänskliga datasetet av riksdagsanföranden.

Läser alla data/anforande-*/<id>.json (Riksdagens öppna data), rensar texten,
filtrerar och samplar ett partibalanserat urval till data/human_riksdag.jsonl.

Körs från Projekt-mappen (TDDE16/Projekt):  python3 scripts/build_human_riksdag.py
"""
import collections
import glob
import html
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "human_riksdag.jsonl"
STATS = DATA / "human_riksdag_stats.txt"

TARGET_N = 500           # antal anföranden i urvalet (62 per parti)
MIN_WORDS, MAX_WORDS = 150, 600
MAX_PER_DEBATE = 2       # högst så många anföranden ur samma debatt -> spridning över ämnen
DEBATE_TYPES = {"ärendedebatt", "interpellationsdebatt"}
PARTIES = {"S", "M", "SD", "C", "V", "KD", "L", "MP"}
SEED = 42
ONLY_MEMBERS = True     # bara riksdagsledamöter, inga statsråd (jämnare partifördelning, en promptmall)


STAGE_NOTE = re.compile(r"\((?:Applåder|Applåd|Munterhet|Skratt|forts\.?[^)]*|Beslut (?:fattades|skulle fattas)[^)]*|[A-ZÅÄÖ ]*TALMANNEN[^)]*)\)")


def clean_text(raw: str, heading: str = "") -> str:
    """Rensa en anförandetext från Riksdagens öppna data.

    - Word-fält: sidhuvuden som <p> STYLEREF Kantrubrik \\* MERGEFORMAT <rubrik></p>
    - HTML: <p> blir styckesbrytning (\\n\\n), övriga taggar tas bort utan mellanslag
    - Protokollnoteringar: (Applåder), (forts. § 10), (Beslut fattades under § 15.), (TALMANNEN: …) m.m.
    - Rubrikrad i början (t.ex. "Kriminalvårdsfrågor") före "Herr/Fru talman!"
    - Tomma stycken och mellanslag före skiljetecken
    """
    raw = raw or ""
    raw = re.sub(r"<p>[^<]*STYLEREF[^<]*</p>", "", raw)
    raw = re.sub(r"STYLEREF.*?MERGEFORMAT[^<]*", "", raw)
    raw = re.sub(r"</p>\s*<p>|<br\s*/?>", "\n\n", raw)
    raw = re.sub(r"<[^>]+>", "", raw)
    raw = html.unescape(raw)
    raw = STAGE_NOTE.sub("", raw)
    raw = re.sub(r"[ \t\u00a0]+", " ", raw)
    raw = re.sub(r" ([,.!?;:])", r"\1", raw)
    paras = [p.strip() for p in raw.split("\n") if p.strip()]
    # Första stycket är ibland bara debattens rubrik.
    if len(paras) > 1 and (paras[0] == (heading or "").strip()
                           or (not re.search(r"[.!?]$", paras[0])
                               and (len(paras[0].split()) <= 8 or re.match(r"(Herr|Fru) ", paras[1])))):
        paras = paras[1:]
    return "\n\n".join(paras)


def topic_from_heading(heading: str, debate_type: str):
    """Ämne för prompten. Interpellationer: texten efter 'om' i 'Svar på interpellation ... om X'."""
    heading = (heading or "").strip()
    if debate_type == "interpellationsdebatt":
        m = re.search(r"\bom (.+)$", heading)
        return m.group(1).strip() if m else None
    return heading or None


def speaker_role(talare: str):
    """('statsråd', 'Näringsministern') eller ('ledamot', None)."""
    m = re.match(r"^(.*?(?:ministern|Statsrådet))\s", talare or "")
    return ("statsråd", m.group(1)) if m else ("ledamot", None)


# Kvalitetskontroller som körs på det färdiga urvalet.
# HARD: får inte förekomma alls – skriptet avslutas med fel om de hittas.
# INFO: rapporteras bara (hanteras senare eller är för få/svåra att rätta automatiskt).
HARD_CHECKS = {
    "Word-fält (STYLEREF/MERGEFORMAT)": r"STYLEREF|MERGEFORMAT",
    "HTML-tagg kvar": r"<[^>]+>",
    "HTML-entitet kvar (&...;)": r"&[#\w]+;",
    "Protokollnotering, t.ex. (Applåder), (forts.), (Beslut fattades …), (TALMANNEN: …)": r"\((?:Applåd|Munterhet|Skratt|forts|Beslut (?:fattades|skulle)|[A-ZÅÄÖ ]*TALMANNEN)",
    "Tomt stycke (3+ radbrytningar)": r"\n{3,}",
    "Enkel radbrytning (ska vara \\n\\n)": r"(?<!\n)\n(?!\n)",
    "Mellanslag före skiljetecken": r" [,.!?;:]",
    "Dubbla mellanslag": r"  ",
    "Blanksteg i början/slutet": r"^\s|\s$",
}
INFO_CHECKS = {
    "Börjar inte med 'Herr/Fru ...'": r"^(?!(?:Herr|Fru) )",
    "Bindestreck som tankstreck ' - ' (normaliseras efter genereringen)": r" - ",
    "Möjlig orddelning från Word, t.ex. 'tillgäng-lighet'": r"\b[a-zåäö]{3,}-[a-zåäö]{3,}\b",
    "Raka citattecken \"": r'"',
}


def validate(sample):
    """Kör kontrollerna. Returnerar (rapportrader, antal hårda fel)."""
    lines, n_errors = ["Kontroller (antal texter som träffas):"], 0
    for name, pattern in HARD_CHECKS.items():
        hits = [c for c in sample if re.search(pattern, c["text"])]
        n_errors += len(hits)
        status = "OK " if not hits else "FEL"
        ex = f"  t.ex. {hits[0]['source_id']}" if hits else ""
        lines.append(f"  [{status}] {name}: {len(hits)}{ex}")
    # Strukturella kontroller
    ids = [c["source_id"] for c in sample]
    texts = [c["text"] for c in sample]
    struct = {
        "Dubblerade source_id": len(ids) - len(set(ids)),
        "Dubblerade texter": len(texts) - len(set(texts)),
        "Tom text": sum(not t for t in texts),
        f"Ordantal utanför {MIN_WORDS}-{MAX_WORDS}": sum(not MIN_WORDS <= c["n_words"] <= MAX_WORDS for c in sample),
        "n_words stämmer inte med texten": sum(c["n_words"] != len(c["text"].split()) for c in sample),
        "Saknar ämne eller parti": sum(not c["amne"] or c["parti"] not in PARTIES for c in sample),
    }
    for name, n in struct.items():
        n_errors += n
        lines.append(f"  [{'OK ' if n == 0 else 'FEL'}] {name}: {n}")
    for name, pattern in INFO_CHECKS.items():
        hits = sum(bool(re.search(pattern, c["text"])) for c in sample)
        lines.append(f"  [info] {name}: {hits}")
    return lines, n_errors


def load_all():
    rows, errors = [], 0
    for f in sorted(glob.glob(str(DATA / "anforande-*" / "*.json"))):
        try:
            rows.append(json.load(open(f, encoding="utf-8-sig"))["anforande"])
        except Exception:
            errors += 1
    return rows, errors


def main():
    random.seed(SEED)
    rows, errors = load_all()
    log = collections.Counter(total=len(rows), read_errors=errors)

    candidates = []
    for a in rows:
        if a.get("replik") != "N":
            log["drop_replik"] += 1; continue
        if a.get("kammaraktivitet") not in DEBATE_TYPES:
            log["drop_debattyp"] += 1; continue
        if a.get("parti") not in PARTIES:
            log["drop_parti"] += 1; continue
        text = clean_text(a.get("anforandetext"), a.get("avsnittsrubrik"))
        n_words = len(text.split())
        if not MIN_WORDS <= n_words <= MAX_WORDS:
            log["drop_langd"] += 1; continue
        topic = topic_from_heading(a.get("avsnittsrubrik"), a["kammaraktivitet"])
        if not topic:
            log["drop_amne"] += 1; continue
        role, title = speaker_role(a.get("talare"))
        if ONLY_MEMBERS and role != "ledamot":
            log["drop_statsrad"] += 1; continue
        candidates.append({
            "source_id": f"rd-{a['dok_id']}-{a['anforande_nummer']}",
            "riksmote": a.get("dok_rm"),
            "datum": (a.get("dok_datum") or "")[:10],
            "debattyp": a["kammaraktivitet"],
            "rubrik": a.get("avsnittsrubrik"),
            "amne": topic,
            "parti": a["parti"],
            "roll": role,
            "titel": title,
            "talare": a.get("talare"),
            "n_words": n_words,
            "text": text,
        })
    log["kandidater"] = len(candidates)

    # Sampla: blanda, högst MAX_PER_DEBATE per debatt, lika många per parti
    # (interpellationer ställs mest av oppositionen, så utan kvot dominerar M).
    random.shuffle(candidates)
    per_debate = collections.Counter()
    by_party = collections.defaultdict(list)
    for c in candidates:
        key = (c["source_id"].split("-")[1], c["rubrik"])  # dok_id + rubrik = en debatt
        if per_debate[key] < MAX_PER_DEBATE:
            per_debate[key] += 1
            by_party[c["parti"]].append(c)
    quota = TARGET_N // len(by_party)
    sample = []
    for party in sorted(by_party):
        sample += by_party[party][:quota]
    sample.sort(key=lambda c: c["source_id"])

    with open(OUT, "w", encoding="utf-8") as f:
        for c in sample:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    C = collections.Counter
    nw = sorted(c["n_words"] for c in sample)
    lines = [
        f"Skrivet: {OUT.name}  ({len(sample)} anföranden)",
        "Filtrering: " + ", ".join(f"{k}={v}" for k, v in log.items()),
        f"Per riksmöte: {dict(sorted(C(c['riksmote'] for c in sample).items()))}",
        f"Per debattyp: {dict(C(c['debattyp'] for c in sample))}",
        f"Per parti: {dict(C(c['parti'] for c in sample).most_common())}",
        f"Per roll: {dict(C(c['roll'] for c in sample))}",
        f"Unika ämnen: {len({c['amne'] for c in sample})}",
        f"Ord: min {nw[0]}, median {nw[len(nw)//2]}, max {nw[-1]}",
    ]
    check_lines, n_errors = validate(sample)
    lines += check_lines
    STATS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if n_errors:
        raise SystemExit(f"\n{n_errors} fel hittades i urvalet – se ovan. Rätta clean_text() och kör igen.")
    print("\nAlla hårda kontroller OK.")


if __name__ == "__main__":
    main()
