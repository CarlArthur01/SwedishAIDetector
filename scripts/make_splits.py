"""Fix the train/dev/test split per source text BEFORE anything is generated.

Reads data/human_riksdag.jsonl and data/human_diva.jsonl and writes data/splits.json:
{"rd-H5096-15": "train", "diva-1234567": "test", ...}

70/15/15 per genre, stratified on party (riksdag) or research area (abstracts). All AI versions
of a source text later get the same split as the source, so nothing leaks between train and test.

Run from the Projekt folder:  python3 scripts/make_splits.py
"""
import collections
import json
import os
import random

OUT = "data/splits.json"
SOURCES = {"riksdag": ("data/human_riksdag.jsonl", "parti"), "abstract": ("data/human_diva.jsonl", "omrade")}


def main():
    if os.path.exists(OUT):
        raise SystemExit(f"{OUT} already exists: the split is fixed. Delete it by hand to redo it.")
    random.seed(42)
    splits = {}
    for genre, (path, strata) in SOURCES.items():
        groups = collections.defaultdict(list)
        for line in open(path, encoding="utf-8"):
            row = json.loads(line)
            groups[row[strata]].append(row["source_id"])
        for key in sorted(groups):
            ids = sorted(groups[key])
            random.shuffle(ids)
            n_train, n_dev = round(len(ids) * 0.70), round(len(ids) * 0.15)
            for i, source_id in enumerate(ids):
                splits[source_id] = "train" if i < n_train else "dev" if i < n_train + n_dev else "test"
        print(f"{genre}: {dict(collections.Counter(splits[r] for g in groups.values() for r in g))}")
    open(OUT, "w", encoding="utf-8").write(json.dumps(splits, ensure_ascii=False, indent=0, sort_keys=True))
    print(f"Wrote {OUT} ({len(splits)} source texts)")


if __name__ == "__main__":
    main()
