"""Lås uppdelningen train/dev/test per source_id INNAN något genereras.

Läser data/human_riksdag.jsonl och data/human_diva.jsonl och skriver data/splits.json:
{"rd-H5096-15": "train", "diva-1234567": "test", ...}

Uppdelningen görs per genre (70/15/15), stratifierat på parti (riksdag) resp. ämnesområde
(abstracts), så att varje del får samma fördelning. Alla AI-versioner av en källtext ärver
källtextens split -> ingen läckage mellan train och test.

Körs från Projekt-mappen (TDDE16/Projekt):  python3 scripts/make_splits.py
"""
import collections
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "splits.json"
SEED = 42
FRACTIONS = {"train": 0.70, "dev": 0.15, "test": 0.15}
SOURCES = {
    "riksdag": (DATA / "human_riksdag.jsonl", "parti"),
    "abstract": (DATA / "human_diva.jsonl", "omrade"),
}


def split_group(ids):
    ids = sorted(ids)
    random.shuffle(ids)
    n = len(ids)
    n_train, n_dev = round(n * FRACTIONS["train"]), round(n * FRACTIONS["dev"])
    return {**{i: "train" for i in ids[:n_train]},
            **{i: "dev" for i in ids[n_train:n_train + n_dev]},
            **{i: "test" for i in ids[n_train + n_dev:]}}


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT.name} finns redan – uppdelningen är låst. Ta bort filen manuellt om du verkligen vill göra om den.")
    random.seed(SEED)
    splits, lines = {}, []
    for genre, (path, strat_key) in SOURCES.items():
        rows = [json.loads(l) for l in open(path, encoding="utf-8")]
        groups = collections.defaultdict(list)
        for r in rows:
            groups[r[strat_key]].append(r["source_id"])
        genre_splits = {}
        for key in sorted(groups):
            genre_splits.update(split_group(groups[key]))
        splits.update(genre_splits)
        lines.append(f"{genre}: {dict(collections.Counter(genre_splits.values()))} (stratifierat på {strat_key})")
    assert len(splits) == sum(1 for _ in splits), "dubblerade source_id"
    OUT.write_text(json.dumps(splits, ensure_ascii=False, indent=0, sort_keys=True), encoding="utf-8")
    print(f"Skrivet: {OUT.name} ({len(splits)} källtexter)")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
