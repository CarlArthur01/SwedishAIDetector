"""Classic detectors: dumb detector, Naive Bayes and TF-IDF + logistic regression.

For each genre and detector:
  E1/E2: train on human texts + ONE generator, test on human texts + EACH generator -> 3x3 matrix
  E4:    train on one genre, test on the other (same generator)
Training uses split "train", testing split "test". The dev split is kept for BERT.

Output: data/results/classic_results.csv  (one row per experiment)
Run from the Projekt folder:  python3 scripts/train_classic.py
Masked data (after scripts/mask_phrases.py):  python3 scripts/train_classic.py masked
  -> reads data/dataset_masked.jsonl, writes data/results/classic_results_masked.csv
"""
import csv, json, re, sys
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score, roc_curve
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline, make_union
from sklearn.preprocessing import FunctionTransformer, StandardScaler

GENERATORS = ["gemini", "gemma", "mistral"]
GENRES = ["riksdag", "abstract"]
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

def tpr_at_fpr(y, scores, max_fpr=0.01):
    """Share of AI texts caught when at most 1 % of the human texts may be wrongly flagged."""
    fpr, tpr, _ = roc_curve(y, scores)
    return tpr[fpr <= max_fpr].max()


def auroc_ci(y, scores, n=1000):
    """95 % bootstrap interval for AUROC: resample the test texts with replacement n times."""
    values = []
    for _ in range(n):
        idx = rng.integers(0, len(y), len(y))
        if len(set(y[idx])) == 2:
            values.append(roc_auc_score(y[idx], scores[idx]))
    return np.percentile(values, 2.5), np.percentile(values, 97.5)


def evaluate(model, test):
    y = np.array([r["label"] == "ai" for r in test], dtype=int)
    scores = model.predict_proba([r["text"] for r in test])[:, 1]      # probability of "AI"
    lo, hi = auroc_ci(y, scores)
    return {"auroc": roc_auc_score(y, scores), "auroc_lo": lo, "auroc_hi": hi,
            "tpr_at_1fpr": tpr_at_fpr(y, scores), "f1": f1_score(y, scores > 0.5), "n_test": len(y)}


# ---------- Experiments ----------

def subset(data, genre, split, generator):
    """Human texts + one generator's texts (1:1) from one genre and split."""
    return [r for r in data if r["genre"] == genre and r["split"] == split
            and r["generator"] in ("human", generator)]


def main():
    suffix = "_masked" if "masked" in sys.argv[1:] else ""
    data = [json.loads(line) for line in open(f"data/dataset{suffix}.jsonl", encoding="utf-8")]
    results = []
    for detector in ["dum", "nb", "lr"]:
        for genre in GENRES:
            for train_gen in GENERATORS:
                train = subset(data, genre, "train", train_gen)
                model = make_detector(detector).fit([r["text"] for r in train], [r["label"] == "ai" for r in train])
                # E1/E2: same genre, all generators
                for test_gen in GENERATORS:
                    res = evaluate(model, subset(data, genre, "test", test_gen))
                    results.append({"experiment": "E1" if test_gen == train_gen else "E2", "detector": detector,
                                    "train_genre": genre, "test_genre": genre,
                                    "train_gen": train_gen, "test_gen": test_gen, **res})
                # E4: other genre, same generator
                other = "abstract" if genre == "riksdag" else "riksdag"
                res = evaluate(model, subset(data, other, "test", train_gen))
                results.append({"experiment": "E4", "detector": detector, "train_genre": genre, "test_genre": other,
                                "train_gen": train_gen, "test_gen": train_gen, **res})
            print(f"done: {detector} / {genre}")

    Path("data/results").mkdir(parents=True, exist_ok=True)
    with open(f"data/results/classic_results{suffix}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for r in results)

    # Print the AUROC matrices (row = trained on, column = tested on)
    for detector in ["dum", "nb", "lr"]:
        for genre in GENRES:
            print(f"\nAUROC  {detector} / {genre}   (row = trained on, column = tested on)")
            print(" " * 9 + "".join(f"{g:>9}" for g in GENERATORS))
            for tr in GENERATORS:
                row = [r["auroc"] for r in results if r["detector"] == detector and r["train_genre"] == genre
                       and r["test_genre"] == genre and r["train_gen"] == tr for te in [r["test_gen"]]]
                print(f"{tr:>9}" + "".join(f"{v:9.3f}" for v in row))


if __name__ == "__main__":
    main()
