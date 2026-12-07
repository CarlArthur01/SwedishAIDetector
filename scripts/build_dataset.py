"""Bygger data/dataset.jsonl: alla mänskliga texter + alla AI-texter, rengjorda på samma sätt.

Körs från Projekt-mappen:  python3 scripts/build_dataset.py
"""
import json, re, unicodedata
from collections import Counter

GENRES = {"riksdag": "data/human_riksdag.jsonl", "abstract": "data/human_diva.jsonl"}
GENERATORS = ["gemini", "gemma", "mistral"]


# ---------- Läsa filer ----------

def read_jsonl(path):
    """En JSONL-fil har ett JSON-objekt per rad. Returnerar en lista med alla rader."""
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


# ---------- Rengöring (samma för mänskliga och AI-texter) ----------

def remove_markdown(text):
    """AI-texter innehåller ibland **fetstil**, *kursiv*, rubriker (#) och punktlistor (-, 1.)."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)                       # **ord** -> ord
    text = re.sub(r"__(.+?)__", r"\1", text)                           # __ord__ -> ord
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", text)         # *ord*   -> ord
    text = re.sub(r"(?m)^\s*(#+|[-*•]|\d+[.)])\s+", "", text)         # rubrik/listmarkör i början av en rad
    return text


def remove_keywords(text):
    """Klipp bort 'Nyckelord: ...' (och allt efter) – AI:n lade ofta till det sist i abstracts."""
    return re.split(r"(?i)\b(?:nyckelord|sökord|keywords?)\s*[:：]", text)[0]


def join_paragraphs(text):
    """Gör om stycken till en enda löpande text (AI-texterna hade färre stycken än de mänskliga)."""
    return " ".join(line.strip() for line in text.split("\n") if line.strip())


def normalize_typography(text):
    """Samma tecken i alla texter: riksdagen skriver ' - ', AI:n skriver '–' eller '—'."""
    text = re.sub(r"\s*[–—]\s*|\s+-\s+", " – ", text)    # alla tankstreck -> ' – ' (bindestreck i ord rörs inte)
    for fancy in "”“„«»":
        text = text.replace(fancy, '"')                  # alla citattecken -> "
    text = text.replace("’", "'").replace("‘", "'").replace("…", "...")
    return re.sub(r"\s+", " ", text).strip()             # bort med dubbla mellanslag


def clean(text):
    # Some DiVA abstracts store å/ä/ö as two code points (a + ring). Join them into one
    # (NFC), otherwise the tokenizer splits "första" into "fo rsta" - a fake human signal.
    text = unicodedata.normalize("NFC", text)
    text = remove_markdown(text)
    text = join_paragraphs(text)
    text = remove_keywords(text)
    return normalize_typography(text)


def is_broken(text):
    """En trasig generering upprepar samma fras om och om igen. Räkna hur ofta den vanligaste
    följden av 4 ord förekommer – i normala texter högst ~6 gånger, i trasiga hundratals."""
    words = text.split()
    four_grams = Counter(zip(words, words[1:], words[2:], words[3:]))
    return max(four_grams.values(), default=0) > 20


# ---------- Huvudprogram ----------

def main():
    splits = json.load(open("data/splits.json", encoding="utf-8"))
    dataset = []

    for genre, human_path in GENRES.items():
        # 1. Samla alla fyra versioner av varje källtext: {source_id: {"human": text, "gemini": text, ...}}
        versions = {}
        for row in read_jsonl(human_path):
            versions[row["source_id"]] = {"human": row["text"]}
        for gen in GENERATORS:
            for row in read_jsonl(f"data/generated/{genre}_{gen}.jsonl"):
                versions[row["source_id"]][gen] = row["raw_output"]

        # 2. Rengör och spara. Är någon version trasig tas källtexten bort helt, så att alla
        #    klasser fortfarande har samma källtexter.
        for source_id, texts in sorted(versions.items()):
            if len(texts) != 4 or any(is_broken(t) for t in texts.values()):
                print(f"Tar bort {source_id}: saknar en version eller har en trasig generering")
                continue
            for gen, text in texts.items():
                text = clean(text)
                dataset.append({
                    "text_id": f"{source_id}-{gen}",
                    "source_id": source_id,
                    "genre": genre,
                    "label": "human" if gen == "human" else "ai",
                    "generator": gen,
                    "split": splits[source_id],
                    "n_words": len(text.split()),
                    "text": text,
                })

    with open("data/dataset.jsonl", "w", encoding="utf-8") as f:
        for row in dataset:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    # 3. Sammanfattning och kontroller
    print(f"\nSkrivet: data/dataset.jsonl ({len(dataset)} texter)")
    for genre in GENRES:
        counts = Counter(r["generator"] for r in dataset if r["genre"] == genre)
        print(f"  {genre}: {dict(counts)}")

    problems = {
        "radbrytningar":         lambda t: "\n" in t,
        "markdown (**)":         lambda t: "**" in t,
        "nyckelord":             lambda t: re.search(r"(?i)\bnyckelord\s*:", t),
        "långt tankstreck —":    lambda t: "—" in t,
        "typografiska citat":    lambda t: any(c in t for c in "”“„«»’‘"),
        "tom text":              lambda t: not t,
    }
    ok = True
    for name, test in problems.items():
        n = sum(1 for r in dataset if test(r["text"]))
        print(f"  {'OK ' if n == 0 else 'FEL'} {name}: {n}")
        ok = ok and n == 0
    if not ok:
        raise SystemExit("Rengöringen missade något – se FEL ovan.")


if __name__ == "__main__":
    main()
