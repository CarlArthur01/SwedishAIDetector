"""Show a word in context (keyword in context), to help label marker words. Train split only.

Run from the Projekt folder:  python3 scripts/show_word.py riksdag måste
"""
import json
import random
import re
import sys

genre, word = sys.argv[1], sys.argv[2].lower()
data = [json.loads(line) for line in open("data/dataset.jsonl", encoding="utf-8")]
random.seed(0)
for label in ["ai", "human"]:
    texts = [r for r in data if r["genre"] == genre and r["split"] == "train" and r["label"] == label]
    hits = [(r["generator"], m) for r in texts for m in re.finditer(rf"\b{re.escape(word)}\b", r["text"], re.I)]
    print(f"\n--- {label}: {len(hits)} occurrences ---")
    for generator, m in random.sample(hits, min(6, len(hits))):
        text = m.string
        print(f"[{generator:7}] ...{text[max(0, m.start() - 60):m.end() + 60]}...")
