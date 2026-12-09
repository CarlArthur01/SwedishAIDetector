"""Deletion test: do the detectors really rely on the marker words?

The marker words are the labelled top-20 lists in data/results/marker_words.md (pooled AI, train split).
Each detector is trained on normal texts (human + one generator, train split), the threshold is set on the normal
dev split, and then the TEST texts are changed by deleting words:
  original       nothing deleted
  ai_markers     the 20 words most typical of AI text
  human_markers  the 20 words most typical of human text
  all_markers    both lists (40 words)
  random_1..3    40 random words with about the same frequency as the markers (control: deleting any words
                 makes the text ungrammatical, so only a larger drop than this means something)
  label_<x>      all marker words with label x (both lists), for labels with at least 3 words
If AUROC/TPR fall much more than for the random words, the detector really used those words.
Everything is done on full texts and on 50-word excerpts (first 50 words, threshold recalibrated on dev excerpts
of the same length), because full texts are at the ceiling.

Run from the Projekt folder:
  python3 scripts/deletion_test.py         # NB and LR  -> data/results/deletion_results_classic.csv
  python3 scripts/deletion_test.py bert    # KB-BERT, seed 0 (GPU) -> data/results/deletion_results_bert.csv
"""
import csv
import json
import random
import re
import sys
from collections import Counter

from train_classic import GENERATORS, cut, dev_threshold, evaluate, make_detector, subset

RANDOM_DRAWS = 3
LENGTHS = [None, 50]   # None = full text


def read_markers(genre):
    """{word: label} from the two pooled lists of this genre in marker_words.md."""
    markers, side, in_list = {}, None, False
    for line in open("data/results/marker_words.md", encoding="utf-8"):
        if line.startswith("## "):
            side = "towards AI" if "towards AI" in line else "towards human"
            in_list = line.split()[1] == genre and "gemini gemma mistral" in line
        elif in_list and line.startswith("| ") and not line.startswith("| word"):
            cells = [c.strip() for c in line.split("|")]
            markers[cells[1]] = (side, cells[5])
    return markers


def matched_random(data, genre, markers, seed):
    """For each marker word, a random non-marker word of about the same frequency (train split)."""
    counts = Counter(w for r in data if r["genre"] == genre and r["split"] == "train"
                     for w in re.findall(r"\w+", r["text"].lower()))
    by_freq = [w for w, _ in counts.most_common()]
    rng = random.Random(seed)
    chosen = set()
    for m in markers:
        i = by_freq.index(m)
        candidates = [w for w in by_freq[max(0, i - 10):i + 11] if w not in markers and w not in chosen]
        chosen.add(rng.choice(candidates))
    return chosen


def delete(rows, words):
    """Copies of the rows with the given words removed from the text (whole words, any case)."""
    if not words:
        return rows
    pattern = re.compile(r"\b(" + "|".join(map(re.escape, words)) + r")\b", re.IGNORECASE)
    return [{**r, "text": re.sub(r"\s+", " ", pattern.sub("", r["text"])).strip()} for r in rows]


def conditions(data, genre):
    markers = read_markers(genre)
    conds = {"original": set(),
             "ai_markers": {w for w, (side, _) in markers.items() if side == "towards AI"},
             "human_markers": {w for w, (side, _) in markers.items() if side == "towards human"},
             "all_markers": set(markers)}
    for i in range(1, RANDOM_DRAWS + 1):
        conds[f"random_{i}"] = matched_random(data, genre, markers, seed=i)
    labels = Counter(label for _, label in markers.values())
    for label in sorted(l for l, n in labels.items() if n >= 3):
        conds[f"label_{label}"] = {w for w, (_, l) in markers.items() if l == label}
    return conds


def main():
    use_bert = "bert" in sys.argv[1:]
    if use_bert:
        import train_bert as tb
    data = [json.loads(line) for line in open("data/dataset.jsonl", encoding="utf-8")]
    detectors = ["bert"] if use_bert else ["nb", "lr"]
    results = []
    for genre in ["riksdag", "abstract"]:
        conds = conditions(data, genre)
        for detector in detectors:
            for train_gen in GENERATORS:
                train, dev = subset(data, genre, "train", train_gen), subset(data, genre, "dev", train_gen)
                if use_bert:
                    model = tb.train(train, seed=0)
                else:
                    model = make_detector(detector).fit([r["text"] for r in train], [r["label"] == "ai" for r in train])
                for length in LENGTHS:
                    dev_n = cut(dev, length) if length else dev
                    threshold = tb.dev_threshold(model, dev_n) if use_bert else dev_threshold(model, dev_n)
                    for name, words in conds.items():
                        for test_gen in GENERATORS:
                            test = subset(data, genre, "test", test_gen)
                            test = delete(cut(test, length) if length else test, words)   # cut first, then delete
                            res = tb.evaluate(model, test, threshold)[0] if use_bert else evaluate(model, test, threshold, ci=False)
                            results.append({"detector": detector, "genre": genre, "length": length or "full",
                                            "train_gen": train_gen, "test_gen": test_gen, "condition": name,
                                            "n_words_deleted": len(words),
                                            **{k: round(float(res[k]), 4) for k in ["auroc", "tpr", "fpr"]}})
                print(f"done: {detector} / {genre} / {train_gen}")

    path = f"data/results/deletion_results_{'bert' if use_bert else 'classic'}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    # Summary: mean over the 3x3 generator pairs
    print("\nmean AUROC / TPR / FPR over all generator pairs")
    for detector in detectors:
        for genre, length in [(g, l or "full") for g in ["riksdag", "abstract"] for l in LENGTHS]:
            print(f"\n{detector} / {genre} / {length} words")
            for name in conditions(data, genre):
                rows = [r for r in results if r["detector"] == detector and r["genre"] == genre
                        and r["length"] == length and r["condition"] == name]
                print(f"  {name:22} ({rows[0]['n_words_deleted']:2} words) "
                      + " / ".join(f"{sum(r[m] for r in rows) / len(rows):.3f}" for m in ["auroc", "tpr", "fpr"]))
    print(f"\nWrote {path}")


if __name__ == "__main__":
    main()
