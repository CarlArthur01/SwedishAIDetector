"""Make a masked copy of the dataset without the riksdag "procedure phrases".

The sentence clustering (analyze_features.py) showed that some riksdag clusters are almost only
AI or almost only human, and that they consist of debate procedure, not of writing style:
  - AI:    "Tack, fru talman."  /  "Tack för ordet."
  - human: "Jag yrkar bifall till reservation 7."  and addressing "statsrådet" / "ministern"
These phrases exist because a real speech is part of a debate, while an AI speech stands alone.
A detector that relies on them detects the debate setting, not AI text.

Here every sentence that contains one of the phrases below is removed, in ALL texts (human and
AI alike). The abstracts are copied unchanged: their AI-only clusters ("bidrar med insikter",
"betonar vikten av") are writing style, which is exactly what a detector should be allowed to use.

Output: data/dataset_masked.jsonl  (same format as data/dataset.jsonl)
Run from the Projekt folder:  python3 scripts/mask_phrases.py
"""
import json
import re

# One pattern per phrase type. A sentence that matches any of them is removed.
PROCEDURE = re.compile(
    r"talman"                     # "Herr talman!", "Tack, fru talman."
    r"|tack för ordet"            # "Tack för ordet!"
    r"|\bbifall|\byrka"           # "Jag yrkar bifall till reservation 7."
    r"|\bstatsrådet\b|\bministern\b",   # addressing the minister in an interpellation debate
    re.IGNORECASE,
)


def mask(text):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return " ".join(s for s in sentences if not PROCEDURE.search(s))


def main():
    rows = [json.loads(line) for line in open("data/dataset.jsonl", encoding="utf-8")]
    removed = {}   # generator -> (words before, words after)
    with open("data/dataset_masked.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            if r["genre"] == "riksdag":
                before = len(r["text"].split())
                r["text"] = mask(r["text"])
                r["n_words"] = len(r["text"].split())
                b, a = removed.get(r["generator"], (0, 0))
                removed[r["generator"]] = (b + before, a + r["n_words"])
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("Wrote data/dataset_masked.jsonl")
    print("Share of riksdag words removed:")
    for gen, (before, after) in removed.items():
        print(f"  {gen:>8}: {1 - after / before:.1%}")
    empty = sum(1 for r in rows if not r["text"].strip())
    print(f"Empty texts after masking: {empty}")


if __name__ == "__main__":
    main()
