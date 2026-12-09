"""Classic detectors: dumb detector, Naive Bayes and TF-IDF + logistic regression.

For each genre and detector:
  E1/E2: train on human texts + ONE generator, test on human texts + EACH generator -> 3x3 matrix
  E4:    train on one genre, test on the other (same generator)
Training uses split "train", testing split "test".
The decision threshold is fixed on the dev split of the TRAINING data (human texts, 5 % false positives)
and then used unchanged on every test set, as a real user would have to do.

Length curve: the same models (trained on full texts) are tested on texts cut to their first
25/50/100/200 words, with the dev threshold recomputed on dev texts cut to the same length.

Output: data/results/classic_results.csv  (one row per experiment)
        data/results/classic_length_results.csv  (length curve)
Run from the Projekt folder:  python3 scripts/train_classic.py
Masked data (after scripts/mask_phrases.py):  python3 scripts/train_classic.py masked
  -> reads data/dataset_masked.jsonl, writes data/results/classic_results_masked.csv
"""
import csv, json, re, sys
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline, make_union
from sklearn.preprocessing import FunctionTransformer, StandardScaler

GENERATORS = ["gemini", "gemma", "mistral"]
GENRES = ["riksdag", "abstract"]
LENGTHS = [25, 50, 100, 200]   # words kept from the start of each text in the length curve
TARGET_FPR = 0.05   # share of human dev texts allowed above the threshold (1 % = under one text in dev)
rng = np.random.default_rng(42)


# ---------- Detectors ----------

def surface_features(texts):
    """The only information the dumb detector gets: length and punctuation, no words."""
    rows = []
    for t in texts:
        words = t.split()
        sentences = max(1, len(re.findall(r"[.!?]+", t)))
        n = max(1, len(words))
        rows.append([len(words), sentences, len(words) / sentences, np.mean([len(w) for w in words]),
                     *[t.count(c) / n for c in [",", ".", "!", "?", ":", ";", "–", '"', "("]]])
    return np.array(rows)


def make_detector(name):
    if name == "dum":            # leakage check
        return make_pipeline(FunctionTransformer(surface_features), StandardScaler(),
                             LogisticRegression(max_iter=1000))
    if name == "nb":             # Lab 2: word counts + Multinomial Naive Bayes
        return make_pipeline(CountVectorizer(min_df=2), MultinomialNB())
    if name == "lr":             # TF-IDF on words (1-2-grams) and characters (3-5-grams) + logistic regression
        tfidf = make_union(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                           TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, sublinear_tf=True))
        return make_pipeline(tfidf, LogisticRegression(max_iter=2000))
    raise ValueError(name)


# ---------- Metrics ----------

def ai_scores(model, rows):
    """log P(AI) - log P(human) per text. Used instead of the probability, which Naive Bayes rounds to 0 or 1."""
    log_probs = model.predict_log_proba([r["text"] for r in rows])
    return log_probs[:, 1] - log_probs[:, 0]


def dev_threshold(model, dev):
    """Score that only TARGET_FPR of the human dev texts exceed."""
    human = [r for r in dev if r["label"] == "human"]
    return np.quantile(ai_scores(model, human), 1 - TARGET_FPR)


def auroc_ci(y, scores, n=1000):
    """95 % bootstrap interval for AUROC: resample the test texts with replacement n times."""
    values = []
    for _ in range(n):
        idx = rng.integers(0, len(y), len(y))
        if len(set(y[idx])) == 2:
            values.append(roc_auc_score(y[idx], scores[idx]))
    return np.percentile(values, 2.5), np.percentile(values, 97.5)


def evaluate(model, test, threshold, ci=True):
    """AUROC (no threshold needed) + what happens with the threshold fixed on the training dev split."""
    y = np.array([r["label"] == "ai" for r in test], dtype=int)
    scores = ai_scores(model, test)
    lo, hi = auroc_ci(y, scores) if ci else (np.nan, np.nan)      # the bootstrap is the slow part
    flagged = scores > threshold
    return {"auroc": roc_auc_score(y, scores), "auroc_lo": lo, "auroc_hi": hi,
            "tpr": flagged[y == 1].mean(), "fpr": flagged[y == 0].mean(), "f1": f1_score(y, flagged),
            "n_test": len(y)}


# ---------- Experiments ----------

def subset(data, genre, split, generator):
    """Human texts + one generator's texts (1:1) from one genre and split."""
    return [r for r in data if r["genre"] == genre and r["split"] == split
            and r["generator"] in ("human", generator)]


def cut(rows, n_words):
    """Copies of the rows with each text cut to its first n_words words."""
    return [{**r, "text": " ".join(r["text"].split()[:n_words])} for r in rows]


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def main():
    suffix = "_masked" if "masked" in sys.argv[1:] else ""
    data = [json.loads(line) for line in open(f"data/dataset{suffix}.jsonl", encoding="utf-8")]
    results, length_results = [], []
    for detector in ["dum", "nb", "lr"]:
        for genre in GENRES:
            for train_gen in GENERATORS:
                train = subset(data, genre, "train", train_gen)
                model = make_detector(detector).fit([r["text"] for r in train], [r["label"] == "ai" for r in train])
                dev = subset(data, genre, "dev", train_gen)
                threshold = dev_threshold(model, dev)
                # E1/E2: same genre, all generators
                for test_gen in GENERATORS:
                    res = evaluate(model, subset(data, genre, "test", test_gen), threshold)
                    results.append({"experiment": "E1" if test_gen == train_gen else "E2", "detector": detector,
                                    "train_genre": genre, "test_genre": genre,
                                    "train_gen": train_gen, "test_gen": test_gen, **res})
                # E4: other genre, same generator
                other = "abstract" if genre == "riksdag" else "riksdag"
                res = evaluate(model, subset(data, other, "test", train_gen), threshold)
                results.append({"experiment": "E4", "detector": detector, "train_genre": genre, "test_genre": other,
                                "train_gen": train_gen, "test_gen": train_gen, **res})
                # Length curve: same genre, all generators, threshold recomputed per length
                for n_words in LENGTHS:
                    threshold_n = dev_threshold(model, cut(dev, n_words))
                    for test_gen in GENERATORS:
                        res = evaluate(model, cut(subset(data, genre, "test", test_gen), n_words), threshold_n)
                        length_results.append({"detector": detector, "genre": genre, "train_gen": train_gen,
                                               "test_gen": test_gen, "n_words": n_words, **res})
            print(f"done: {detector} / {genre}")

    Path("data/results").mkdir(parents=True, exist_ok=True)
    write_csv(f"data/results/classic_results{suffix}.csv", results)
    write_csv(f"data/results/classic_length_results{suffix}.csv", length_results)

    # Print the matrices (row = trained on, column = tested on)
    for metric in ["auroc", "tpr", "fpr"]:
        for detector in ["dum", "nb", "lr"]:
            for genre in GENRES:
                print(f"\n{metric.upper()}  {detector} / {genre}   (row = trained on, column = tested on)")
                print(" " * 9 + "".join(f"{g:>9}" for g in GENERATORS))
                for tr in GENERATORS:
                    row = [r[metric] for r in results if r["detector"] == detector and r["train_genre"] == genre
                           and r["test_genre"] == genre and r["train_gen"] == tr]
                    print(f"{tr:>9}" + "".join(f"{v:9.3f}" for v in row))
    print("\nE4 (other genre): detector, trained on, tested on, generator, AUROC, TPR, FPR")
    for r in results:
        if r["experiment"] == "E4":
            print(f"  {r['detector']:4} {r['train_genre']:>8} -> {r['test_genre']:8} {r['train_gen']:8} "
                  f"{r['auroc']:.3f}  {r['tpr']:.2f}  {r['fpr']:.2f}")

    # Length curve, averaged over the 3x3 generator pairs: diagonal (seen) vs off-diagonal (unseen)
    print("\nLength curve: mean AUROC / TPR / FPR, seen generator | unseen generator")
    for detector in ["dum", "nb", "lr"]:
        for genre in GENRES:
            for n_words in LENGTHS:
                rows = [r for r in length_results if r["detector"] == detector and r["genre"] == genre
                        and r["n_words"] == n_words]
                parts = []
                for seen in [True, False]:
                    sel = [r for r in rows if (r["train_gen"] == r["test_gen"]) == seen]
                    parts.append(" / ".join(f"{np.mean([r[m] for r in sel]):.3f}" for m in ["auroc", "tpr", "fpr"]))
                print(f"  {detector:4} {genre:8} {n_words:>4} words:  {parts[0]}  |  {parts[1]}")


if __name__ == "__main__":
    main()
