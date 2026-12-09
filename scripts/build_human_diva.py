"""Build the human thesis-abstract dataset.

Reads the DiVA exports (CSV, all metadata, version 2) in data/diva/*.csv, cleans and filters the
abstracts, and samples 500 spread over research areas -> data/human_diva.jsonl (+ human_diva_stats.txt).

Run from the Projekt folder:  python3 scripts/build_human_diva.py
"""
import collections
import csv
import glob
import html
import json
import random
import re

OUT = "data/human_diva.jsonl"
STATS = "data/human_diva_stats.txt"
TARGET_N = 500
MIN_WORDS, MAX_WORDS = 100, 400
YEARS = range(2015, 2022)          # before ChatGPT

# Research areas (first digit of the Swedish national subject classification in "Categories")
AREAS = {"1": "naturvetenskap", "2": "teknik", "3": "medicin och hälsa",
         "4": "lantbruk och veterinär", "5": "samhällsvetenskap", "6": "humaniora och konst"}

# Common function words, used to guess the language of a text
SV = set("och att det som är för på med en av inte har till den de om ett var kan också vid".split())
EN = set("the and of to is in that this for with are was study were be by an as on".split())

HEADING = re.compile(r"^(sammanfattning|abstract|abstrakt|resumé|resume|referat|svensk sammanfattning)\s*[:.]?$", re.I)
KEYWORD_LINE = re.compile(r"^(nyckelord|sökord|keywords?|key words|ämnesord)\s*[:：]", re.I)
csv.field_size_limit(10**9)

# Things that must not be left in any text after cleaning
CHECKS = {
    "HTML tag": r"<[^>]+>",
    "HTML entity": r"&[#\w]+;",
    "heading 'Sammanfattning/Abstract'": r"^(?:Sammanfattning|Abstract|Abstrakt)\s*$",
    "keyword line": r"(?im)^(?:nyckelord|keywords?)\s*[:：]",
    "empty paragraph": r"\n{3,}",
    "single line break": r"(?<!\n)\n(?!\n)",
    "space before punctuation": r" [,.!?;:]",
    "double space": r"  ",
    "space at start/end": r"^\s|\s$",
}


def language(text):
    """'sv', 'en' or 'unclear', from counts of common function words."""
    words = re.findall(r"[a-zåäöéü]+", text.lower())
    sv, en = sum(w in SV for w in words), sum(w in EN for w in words)
    if sv >= 3 and sv > 3 * en:
        return "sv"
    if en >= 3 and en > 3 * sv:
        return "en"
    return "unclear"


def clean_abstract(raw):
    """Return the cleaned abstract, or None if it is not (only) Swedish."""
    paras = []
    for p in re.split(r"</p>\s*<p[^>]*>|<br\s*/?>|\n", html.unescape(raw or "")):
        p = re.sub(r"<[^>]+>", "", p)
        p = re.sub(r"[ \t ​﻿]+", " ", p).strip()   # also no-break and zero-width spaces
        p = re.sub(r" ([,.!?;:])", r"\1", p)
        if p and not HEADING.match(p) and not KEYWORD_LINE.match(p):
            paras.append(p)
    if not paras or any(language(p) == "en" for p in paras) or language(" ".join(paras)) != "sv":
        return None                                               # also mixed Swedish + English
    return "\n\n".join(paras)


def clean_title(t):
    t = html.unescape(re.sub(r"<[^>]+>", "", t or ""))
    t = re.sub(r"\s+", " ", t).strip()
    m = re.search(r"\s*\(([^()]*)\)\s*$", t)                      # English translation in brackets at the end
    if m and language(m.group(1) + " " + m.group(1)) != "sv" and re.search(r"\b(the|of|and|a|in|on|to)\b", m.group(1), re.I):
        t = t[:m.start()].strip()
    return t


def clean_keywords(k):
    """At most 8 unique keywords, split on ; or ,"""
    k = html.unescape(re.sub(r"<[^>]+>", "", k or "")).strip().rstrip(".")
    parts = [p.strip() for p in re.split(r"[;,]", k) if p.strip()]
    unique = {}
    for p in parts:
        unique.setdefault(p.lower(), p)
    return list(unique.values())[:8]


def main():
    random.seed(42)
    files = sorted(glob.glob("data/diva/*.csv"))
    rows = [r for f in files for r in csv.DictReader(open(f, encoding="utf-8-sig", newline=""))]
    log = collections.Counter(total=len(rows))
    seen_pid, seen_text, candidates = set(), set(), []
    for r in rows:
        pid = (r.get("PID") or "").strip()
        if not pid or pid in seen_pid:
            log["drop_duplicate_pid"] += 1; continue
        seen_pid.add(pid)
        if r.get("Language") != "swe" or not (r.get("PublicationType") or "").startswith("Studentuppsats"):
            log["drop_language_or_type"] += 1; continue
        if not (r.get("Year") or "").isdigit() or int(r["Year"]) not in YEARS:
            log["drop_year"] += 1; continue
        title, keywords = clean_title(r.get("Title")), clean_keywords(r.get("Keywords"))
        if len(title.split()) < 3 or not keywords:
            log["drop_title_keywords"] += 1; continue
        text = clean_abstract(r.get("Abstract"))
        if text is None:
            log["drop_not_swedish"] += 1; continue
        n_words = len(text.split())
        if not MIN_WORDS <= n_words <= MAX_WORDS:
            log["drop_length"] += 1; continue
        if text in seen_text:
            log["drop_duplicate_text"] += 1; continue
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
    log["candidates"] = len(candidates)

    # The same number per research area where possible; fill up the rest at random
    random.shuffle(candidates)
    by_area = collections.defaultdict(list)
    for c in candidates:
        by_area[c["omrade"]].append(c)
    quota = TARGET_N // len(by_area)
    sample = [c for area in sorted(by_area) for c in by_area[area][:quota]]
    sample += [c for c in candidates if c not in sample][:TARGET_N - len(sample)]
    sample.sort(key=lambda c: c["source_id"])

    with open(OUT, "w", encoding="utf-8") as f:
        for c in sample:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    count = collections.Counter
    words = sorted(c["n_words"] for c in sample)
    lines = [f"Wrote {OUT} ({len(sample)} abstracts) from {len(files)} export file(s)",
             "Filtering: " + ", ".join(f"{k}={v}" for k, v in log.items()),
             f"Per year: {dict(sorted(count(c['ar'] for c in sample).items()))}",
             f"Per research area: {dict(count(c['omrade'] for c in sample).most_common())}",
             f"Per level: {dict(count(c['niva'] for c in sample).most_common())}",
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
