"""Build the human Riksdag dataset.

Reads all data/anforande-*/<id>.json (the Riksdag's open data), cleans the text, filters,
and samples 62 speeches per party -> data/human_riksdag.jsonl (+ human_riksdag_stats.txt).

Run from the Projekt folder:  python3 scripts/build_human_riksdag.py
"""
import collections
import glob
import html
import json
import random
import re

OUT = "data/human_riksdag.jsonl"
STATS = "data/human_riksdag_stats.txt"
TARGET_N = 500                 # 500 // 8 parties = 62 speeches per party
MIN_WORDS, MAX_WORDS = 150, 600
MAX_PER_DEBATE = 2             # at most 2 speeches from the same debate -> many different topics
DEBATE_TYPES = {"ärendedebatt", "interpellationsdebatt"}
PARTIES = {"S", "M", "SD", "C", "V", "KD", "L", "MP"}

# Transcript notes such as (Applåder), (forts. § 10), (Beslut fattades under § 15.), (TALMANNEN: ...)
STAGE_NOTE = re.compile(r"\((?:Applåder|Applåd|Munterhet|Skratt|forts\.?[^)]*|Beslut (?:fattades|skulle fattas)[^)]*|[A-ZÅÄÖ ]*TALMANNEN[^)]*)\)")
MINISTER = re.compile(r"^(.*?(?:ministern|Statsrådet))\s")

# Things that must not be left in any text after cleaning
CHECKS = {
    "Word field": r"STYLEREF|MERGEFORMAT",
    "HTML tag": r"<[^>]+>",
    "HTML entity": r"&[#\w]+;",
    "transcript note": r"\((?:Applåd|Munterhet|Skratt|forts|Beslut (?:fattades|skulle)|[A-ZÅÄÖ ]*TALMANNEN)",
    "empty paragraph": r"\n{3,}",
    "single line break": r"(?<!\n)\n(?!\n)",
    "space before punctuation": r" [,.!?;:]",
    "double space": r"  ",
    "space at start/end": r"^\s|\s$",
}


def clean_text(raw, heading=""):
    raw = raw or ""
    raw = re.sub(r"<p>[^<]*STYLEREF[^<]*</p>", "", raw)        # Word page headers
    raw = re.sub(r"STYLEREF.*?MERGEFORMAT[^<]*", "", raw)
    raw = re.sub(r"</p>\s*<p>|<br\s*/?>", "\n\n", raw)          # HTML paragraphs -> blank line
    raw = re.sub(r"<[^>]+>", "", raw)                           # other tags
    raw = html.unescape(raw)
    raw = STAGE_NOTE.sub("", raw)
    raw = re.sub(r"[ \t ]+", " ", raw)
    raw = re.sub(r" ([,.!?;:])", r"\1", raw)
    paras = [p.strip() for p in raw.split("\n") if p.strip()]
    # The first paragraph is sometimes just the debate heading: drop it
    if len(paras) > 1 and (paras[0] == (heading or "").strip()
                           or (not re.search(r"[.!?]$", paras[0])
                               and (len(paras[0].split()) <= 8 or re.match(r"(Herr|Fru) ", paras[1])))):
        paras = paras[1:]
    return "\n\n".join(paras)


def topic_from_heading(heading, debate_type):
    """Topic for the prompt. Interpellations: the text after 'om' in 'Svar på interpellation ... om X'."""
    heading = (heading or "").strip()
    if debate_type == "interpellationsdebatt":
        m = re.search(r"\bom (.+)$", heading)
        return m.group(1).strip() if m else None
    return heading or None


def main():
    random.seed(42)
    rows = [json.load(open(f, encoding="utf-8-sig"))["anforande"]
            for f in sorted(glob.glob("data/anforande-*/*.json"))]
    log = collections.Counter(total=len(rows))

    candidates = []
    for a in rows:
        text = clean_text(a.get("anforandetext"), a.get("avsnittsrubrik"))
        n_words = len(text.split())
        topic = topic_from_heading(a.get("avsnittsrubrik"), a.get("kammaraktivitet"))
        if a.get("replik") != "N":
            log["drop_reply"] += 1
        elif a.get("kammaraktivitet") not in DEBATE_TYPES:
            log["drop_debate_type"] += 1
        elif a.get("parti") not in PARTIES:
            log["drop_party"] += 1
        elif not MIN_WORDS <= n_words <= MAX_WORDS:
            log["drop_length"] += 1
        elif not topic:
            log["drop_topic"] += 1
        elif MINISTER.match(a.get("talare") or ""):            # members of parliament only, no ministers
            log["drop_minister"] += 1
        else:
            candidates.append({
                "source_id": f"rd-{a['dok_id']}-{a['anforande_nummer']}",
                "riksmote": a.get("dok_rm"),
                "datum": (a.get("dok_datum") or "")[:10],
                "debattyp": a["kammaraktivitet"],
                "rubrik": a.get("avsnittsrubrik"),
                "amne": topic,
                "parti": a["parti"],
                "roll": "ledamot",
                "titel": None,
                "talare": a.get("talare"),
                "n_words": n_words,
                "text": text,
            })
    log["candidates"] = len(candidates)

    # Shuffle, keep at most MAX_PER_DEBATE per debate, then the same number per party
    # (without the quota M dominates, since the opposition asks most interpellations).
    random.shuffle(candidates)
    per_debate = collections.Counter()
    by_party = collections.defaultdict(list)
    for c in candidates:
        debate = (c["source_id"].split("-")[1], c["rubrik"])
        if per_debate[debate] < MAX_PER_DEBATE:
            per_debate[debate] += 1
            by_party[c["parti"]].append(c)
    quota = TARGET_N // len(by_party)
    sample = sorted((c for party in sorted(by_party) for c in by_party[party][:quota]),
                    key=lambda c: c["source_id"])

    with open(OUT, "w", encoding="utf-8") as f:
        for c in sample:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    count = collections.Counter
    words = sorted(c["n_words"] for c in sample)
    lines = [f"Wrote {OUT} ({len(sample)} speeches)",
             "Filtering: " + ", ".join(f"{k}={v}" for k, v in log.items()),
             f"Per session: {dict(sorted(count(c['riksmote'] for c in sample).items()))}",
             f"Per debate type: {dict(count(c['debattyp'] for c in sample))}",
             f"Per party: {dict(count(c['parti'] for c in sample).most_common())}",
             f"Unique topics: {len({c['amne'] for c in sample})}",
             f"Words: min {words[0]}, median {words[len(words) // 2]}, max {words[-1]}"]
    errors = 0
    for name, pattern in CHECKS.items():
        n = sum(bool(re.search(pattern, c["text"])) for c in sample)
        errors += n
        lines.append(f"  {'OK   ' if n == 0 else 'ERROR'} {name}: {n}")
    open(STATS, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    if errors:
        raise SystemExit("Cleaning missed something, see ERROR above.")


if __name__ == "__main__":
    main()
