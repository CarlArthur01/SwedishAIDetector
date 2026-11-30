"""Bygg det mänskliga datasetet av svenska uppsatsabstracts (genre 2).

Läser alla DiVA-exporter (CSV all metadata version 2) i data/diva/*.csv, rensar och
filtrerar abstracten och samplar ett urval spritt över ämnesområden till
data/human_diva.jsonl (+ human_diva_stats.txt). Samma upplägg och kontroller som
build_human_riksdag.py.

Körs från Projekt-mappen (TDDE16/Projekt):  python3 scripts/build_human_diva.py
"""
import collections
import csv
import glob
import html
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
IN_GLOB = str(DATA / "diva" / "*.csv")
OUT = DATA / "human_diva.jsonl"
STATS = DATA / "human_diva_stats.txt"

TARGET_N = 500
MIN_WORDS, MAX_WORDS = 100, 400
YEARS = range(2015, 2022)          # 2015–2021, före ChatGPT
SEED = 42

# Ämnesområden enligt den nationella forskningsämnesklassificeringen (första siffran i Categories)
AREAS = {"1": "naturvetenskap", "2": "teknik", "3": "medicin och hälsa",
         "4": "lantbruk och veterinär", "5": "samhällsvetenskap", "6": "humaniora och konst"}

SV = set("och att det som är för på med en av inte har till den de om ett var kan också vid".split())
EN = set("the and of to is in that this for with are was study were be by an as on".split())

HEADING = re.compile(r"^(sammanfattning|abstract|abstrakt|resumé|resume|referat|svensk sammanfattning)\s*[:.]?$", re.I)
KEYWORD_LINE = re.compile(r"^(nyckelord|sökord|keywords?|key words|ämnesord)\s*[:：]", re.I)
csv.field_size_limit(10**9)


def lang_of(text: str) -> str:
    """Grov språkbedömning med vanliga funktionsord: 'sv', 'en' eller 'oklart'."""
    words = re.findall(r"[a-zåäöéü]+", text.lower())
    s, e = sum(w in SV for w in words), sum(w in EN for w in words)
    if s >= 3 and s > 3 * e:
        return "sv"
    if e >= 3 and e > 3 * s:
        return "en"
    return "oklart"


def html_paragraphs(raw: str):
    raw = html.unescape(raw or "")
    parts = re.split(r"</p>\s*<p[^>]*>|<br\s*/?>|\n", raw)
    out = []
    for p in parts:
        p = re.sub(r"<[^>]+>", "", p)
        p = re.sub(r"[ \t ​﻿]+", " ", p).strip()
        p = re.sub(r" ([,.!?;:])", r"\1", p)
        if p:
            out.append(p)
    return out


def clean_abstract(raw: str):
    """Returnerar (text, orsak). text är None om abstractet ska bort."""
    paras = html_paragraphs(raw)
    paras = [p for p in paras if not HEADING.match(p)]           # "Sammanfattning", "Abstract" …
    paras = [p for p in paras if not KEYWORD_LINE.match(p)]      # "Nyckelord: …"
    if not paras:
        return None, "tomt"
    if any(lang_of(p) == "en" for p in paras) or lang_of(" ".join(paras)) != "sv":
        return None, "ej_svenska"                                # även blandade sv+en
    return "\n\n".join(paras), None


def clean_title(t: str) -> str:
    t = html.unescape(re.sub(r"<[^>]+>", "", t or ""))
    t = re.sub(r"\s+", " ", t).strip()
    m = re.search(r"\s*\(([^()]*)\)\s*$", t)                    # engelsk översättning i slutet
    if m and lang_of(m.group(1) + " " + m.group(1)) != "sv" and re.search(r"\b(the|of|and|a|in|on|to)\b", m.group(1), re.I):
        t = t[:m.start()].strip()
    return t


def clean_keywords(k: str):
    k = html.unescape(re.sub(r"<[^>]+>", "", k or "")).strip().rstrip(".")
    parts = [p.strip() for p in re.split(r"[;,]", k) if p.strip()] if re.search(r"[;,]", k) else ([k] if k else [])
    seen, out = set(), []
    for p in parts:
        if p.lower() not in seen:
            seen.add(p.lower()); out.append(p)
    return out[:8]


def load_rows():
    rows = []
    for f in sorted(glob.glob(IN_GLOB)):
        with open(f, encoding="utf-8-sig", newline="") as fh:
            rows += list(csv.DictReader(fh))
    return rows


HARD_CHECKS = {
    "HTML-tagg kvar": r"<[^>]+>",
    "HTML-entitet kvar (&...;)": r"&[#\w]+;",
    "Rubrik 'Sammanfattning/Abstract' kvar i början": r"^(?:Sammanfattning|Abstract|Abstrakt)\s*$",
    "Nyckelordsrad kvar": r"(?im)^(?:nyckelord|keywords?)\s*[:：]",
    "Tomt stycke (3+ radbrytningar)": r"\n{3,}",
    "Enkel radbrytning (ska vara \\n\\n)": r"(?<!\n)\n(?!\n)",
    "Mellanslag före skiljetecken": r" [,.!?;:]",
    "Dubbla mellanslag": r"  ",
    "Blanksteg i början/slutet": r"^\s|\s$",
}
INFO_CHECKS = {
    "Strukturerat abstract (Bakgrund:/Syfte:/Metod: …)": r"(?m)^(?:Bakgrund|Syfte|Metod|Resultat|Slutsats)\s*:",
    "Bindestreck som tankstreck ' - ' (normaliseras efter genereringen)": r" - ",
    "Typografiskt tankstreck –/—": r"[–—]",
    "Raka citattecken \"": r'"',
    "Typografiska citattecken ” “": r"[”“]",
}


def validate(sample):
    lines, n_errors = ["Kontroller (antal texter som träffas):"], 0
    for name, pattern in HARD_CHECKS.items():
        hits = [c for c in sample if re.search(pattern, c["text"])]
        n_errors += len(hits)
        ex = f"  t.ex. {hits[0]['source_id']}" if hits else ""
        lines.append(f"  [{'OK ' if not hits else 'FEL'}] {name}: {len(hits)}{ex}")
    ids, texts = [c["source_id"] for c in sample], [c["text"] for c in sample]
    struct = {
        "Dubblerade source_id": len(ids) - len(set(ids)),
        "Dubblerade texter": len(texts) - len(set(texts)),
        "Tom text": sum(not t for t in texts),
        f"Ordantal utanför {MIN_WORDS}-{MAX_WORDS}": sum(not MIN_WORDS <= c["n_words"] <= MAX_WORDS for c in sample),
        "n_words stämmer inte med texten": sum(c["n_words"] != len(c["text"].split()) for c in sample),
        "Saknar titel eller nyckelord": sum(not c["titel"] or not c["nyckelord"] for c in sample),
        "Abstract inte bedömt som svenska": sum(lang_of(c["text"]) != "sv" for c in sample),
    }
    for name, n in struct.items():
        n_errors += n
        lines.append(f"  [{'OK ' if n == 0 else 'FEL'}] {name}: {n}")
    for name, pattern in INFO_CHECKS.items():
        lines.append(f"  [info] {name}: {sum(bool(re.search(pattern, c['text'])) for c in sample)}")
    return lines, n_errors


def main():
    random.seed(SEED)
    rows = load_rows()
    log = collections.Counter(total=len(rows))
    seen_pid, seen_text, candidates = set(), set(), []
    for r in rows:
        pid = (r.get("PID") or "").strip()
        if not pid or pid in seen_pid:
            log["drop_dubblett_pid"] += 1; continue
        seen_pid.add(pid)
        if r.get("Language") != "swe" or not (r.get("PublicationType") or "").startswith("Studentuppsats"):
            log["drop_sprak_eller_typ"] += 1; continue
        if not (r.get("Year") or "").isdigit() or int(r["Year"]) not in YEARS:
            log["drop_ar"] += 1; continue
        title, keywords = clean_title(r.get("Title")), clean_keywords(r.get("Keywords"))
        if len(title.split()) < 3 or not keywords:
            log["drop_titel_nyckelord"] += 1; continue
        text, reason = clean_abstract(r.get("Abstract"))
        if text is None:
            log[f"drop_abstract_{reason}"] += 1; continue
        n_words = len(text.split())
        if not MIN_WORDS <= n_words <= MAX_WORDS:
            log["drop_langd"] += 1; continue
        if text in seen_text:
            log["drop_dubblett_text"] += 1; continue
        seen_text.add(text)
        m = re.search(r"\((\d)", r.get("Categories") or "")
        candidates.append({
            "source_id": f"diva-{pid.split(':')[-1]}",
            "pid": pid,
            "ar": int(r["Year"]),
            "titel": title,
            "nyckelord": keywords,
            "omrade": AREAS.get(m.group(1), "okänt") if m else "okänt",
            "kategorier": (r.get("Categories") or "").strip(),
            "niva": (r.get("ThesisLevel") or "").strip(),
            "n_words": n_words,
            "text": text,
        })
    log["kandidater"] = len(candidates)

    # Sampla lika många per ämnesområde där det går; fyll resten slumpvis.
    random.shuffle(candidates)
    by_area = collections.defaultdict(list)
    for c in candidates:
        by_area[c["omrade"]].append(c)
    quota = TARGET_N // max(1, len(by_area))
    sample = []
    for area in sorted(by_area):
        sample += by_area[area][:quota]
    rest = [c for c in candidates if c not in sample]
    sample += rest[:TARGET_N - len(sample)]
    sample.sort(key=lambda c: c["source_id"])

    with open(OUT, "w", encoding="utf-8") as f:
        for c in sample:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    C = collections.Counter
    nw = sorted(c["n_words"] for c in sample)
    lines = [
        f"Skrivet: {OUT.name}  ({len(sample)} abstracts) från {len(glob.glob(IN_GLOB))} exportfil(er)",
        "Filtrering: " + ", ".join(f"{k}={v}" for k, v in log.items()),
        f"Per år: {dict(sorted(C(c['ar'] for c in sample).items()))}",
        f"Per ämnesområde: {dict(C(c['omrade'] for c in sample).most_common())}",
        f"Per nivå: {dict(C(c['niva'] for c in sample).most_common())}",
        f"Titlar som börjar med 'Att': {sum(c['titel'].startswith('Att ') for c in sample)}",
        f"Ord: min {nw[0]}, median {nw[len(nw)//2]}, max {nw[-1]}" if nw else "Ord: -",
    ]
    check_lines, n_errors = validate(sample)
    lines += check_lines
    STATS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if n_errors:
        raise SystemExit(f"\n{n_errors} fel hittades i urvalet – se ovan. Rätta rensningen och kör igen.")
    print("\nAlla hårda kontroller OK.")


if __name__ == "__main__":
    main()
