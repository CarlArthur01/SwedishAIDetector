"""Build data/dataset.jsonl: all human and all AI texts, cleaned in the same way.

Run from the Projekt folder:  python3 scripts/build_dataset.py
"""
import json, re, unicodedata
from collections import Counter

GENRES = {"riksdag": "data/human_riksdag.jsonl", "abstract": "data/human_diva.jsonl"}
GENERATORS = ["gemini", "gemma", "mistral"]


def read_jsonl(path):
    """A JSONL file has one JSON object per line."""
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def clean(text):
    """The same cleaning for human and AI texts."""
    # Some DiVA abstracts store å/ä/ö as two code points (a + ring). NFC joins them, otherwise
    # the tokenizer splits "första" into "fo rsta" - a fake human signal.
    text = unicodedata.normalize("NFC", text)
    # Markdown in AI texts: **bold**, __bold__, *italic*, headings (#) and list markers (-, 1.)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"\1", text)
    text = re.sub(r"(?m)^\s*(#+|[-*•]|\d+[.)])\s+", "", text)
    # One running text (the AI texts had fewer paragraphs than the human ones)
    text = " ".join(line.strip() for line in text.split("\n") if line.strip())
    # Cut 'Nyckelord: ...' and everything after it (the AI often added it to abstracts)
    text = re.split(r"(?i)\b(?:nyckelord|sökord|keywords?)\s*[:：]", text)[0]
    # The same typography everywhere: the Riksdag writes ' - ', the AI '–' or '—'
    text = re.sub(r"\s*[–—]\s*|\s+-\s+", " – ", text)     # all dashes -> ' – ' (hyphens inside words stay)
    for fancy in "”“„«»":
        text = text.replace(fancy, '"')
    text = text.replace("’", "'").replace("‘", "'").replace("…", "...")
    return re.sub(r"\s+", " ", text).strip()


def is_broken(text):
    """A broken generation repeats the same phrase over and over. Normal texts repeat their most
    common 4-word sequence at most ~6 times, broken ones hundreds of times."""
    words = text.split()
    return max(Counter(zip(words, words[1:], words[2:], words[3:])).values(), default=0) > 20


def main():
    splits = json.load(open("data/splits.json", encoding="utf-8"))
    dataset = []
    for genre, human_path in GENRES.items():
        # All four versions of each source text: {source_id: {"human": text, "gemini": text, ...}}
        versions = {row["source_id"]: {"human": row["text"]} for row in read_jsonl(human_path)}
        for gen in GENERATORS:
            for row in read_jsonl(f"data/generated/{genre}_{gen}.jsonl"):
                versions[row["source_id"]][gen] = row["raw_output"]

        # If one version is broken, the whole source text is removed, so all classes keep the same sources
        for source_id, texts in sorted(versions.items()):
            if len(texts) != 4 or any(is_broken(t) for t in texts.values()):
                print(f"Removed {source_id}: a version is missing or broken")
                continue
            for gen, text in texts.items():
                text = clean(text)
                dataset.append({"text_id": f"{source_id}-{gen}", "source_id": source_id, "genre": genre,
                                "label": "human" if gen == "human" else "ai", "generator": gen,
                                "split": splits[source_id], "n_words": len(text.split()), "text": text})

    with open("data/dataset.jsonl", "w", encoding="utf-8") as f:
        for row in dataset:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote data/dataset.jsonl ({len(dataset)} texts)")
    for genre in GENRES:
        print(f"  {genre}: {dict(Counter(r['generator'] for r in dataset if r['genre'] == genre))}")

    # Check that the cleaning worked
    left = {"line break": "\n", "markdown": "**", "long dash": "—", "curly quote": "”"}
    for name, s in left.items():
        n = sum(s in r["text"] for r in dataset)
        print(f"  {'OK   ' if n == 0 else 'ERROR'} {name}: {n}")


if __name__ == "__main__":
    main()
