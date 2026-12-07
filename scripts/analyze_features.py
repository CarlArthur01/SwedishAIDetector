"""Which words and phrases separate human from AI text?

Part 1 - Top lists: train Naive Bayes on human texts + one generator and rank words and
         word pairs by how much more likely they are in AI text than in human text.
Part 2 - Sentence clustering: split all texts into sentences, group similar sentences with
         TF-IDF + k-means (as in Lab 4), and look for clusters that contain almost only AI
         sentences or almost only human sentences. Those clusters point to fixed phrases
         (e.g. "Tack, herr talman!") rather than to writing style.

Only the TRAIN split is used, so the test data stays untouched.
Output: data/results/top_features.md and data/results/sentence_clusters.md
Run from the Projekt folder:  python3 scripts/analyze_features.py
"""
import json
import re
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

GENERATORS = ["gemini", "gemma", "mistral"]
GENRES = ["riksdag", "abstract"]
TOP_N = 25          # words to show per list
N_CLUSTERS = 40     # number of sentence clusters per genre


def load_train():
    rows = [json.loads(line) for line in open("data/dataset.jsonl", encoding="utf-8")]
    return [r for r in rows if r["split"] == "train"]


# ---------- Part 1: top lists from Naive Bayes ----------

def top_words(texts, labels):
    """Fit Naive Bayes and return (ai_words, human_words), each a list of (phrase, score).

    score = log P(phrase | AI) - log P(phrase | human).
    Positive: typical for AI. Negative: typical for humans.
    """
    vectorizer = CountVectorizer(ngram_range=(1, 2), min_df=3)   # single words and word pairs
    X = vectorizer.fit_transform(texts)
    nb = MultinomialNB().fit(X, labels)                           # classes are [False, True] = [human, AI]
    score = nb.feature_log_prob_[1] - nb.feature_log_prob_[0]
    words = vectorizer.get_feature_names_out()
    order = np.argsort(score)
    ai_words = [(words[i], score[i]) for i in order[::-1][:TOP_N]]
    human_words = [(words[i], score[i]) for i in order[:TOP_N]]
    return ai_words, human_words


def part1(train, out):
    out.append("# Top lists (Naive Bayes, train split)\n")
    out.append("score = log P(phrase | AI) − log P(phrase | human). Words and word pairs, min. 3 texts.\n")
    for genre in GENRES:
        ai_sets = {}
        for gen in GENERATORS:
            rows = [r for r in train if r["genre"] == genre and r["generator"] in ("human", gen)]
            ai_words, human_words = top_words([r["text"] for r in rows], [r["label"] == "ai" for r in rows])
            ai_sets[gen] = {w for w, _ in ai_words}
            out.append(f"\n## {genre} – human vs {gen}\n")
            out.append("| # | typical for AI | score | typical for humans | score |\n|---|---|---|---|---|")
            for i, ((aw, a_s), (hw, h_s)) in enumerate(zip(ai_words, human_words), 1):
                out.append(f"| {i} | {aw} | {a_s:+.2f} | {hw} | {h_s:+.2f} |")
        # Do the three generators share the same "AI words"? (Jaccard overlap of the top lists)
        out.append(f"\n**Overlap of the AI top-{TOP_N} lists in {genre}** (Jaccard = shared / all):\n")
        for a, b in [("gemini", "gemma"), ("gemini", "mistral"), ("gemma", "mistral")]:
            shared = ai_sets[a] & ai_sets[b]
            out.append(f"- {a}–{b}: {len(shared) / len(ai_sets[a] | ai_sets[b]):.2f}  (shared: {', '.join(sorted(shared)) or '–'})")
        common = set.intersection(*ai_sets.values())
        out.append(f"- in all three lists: {', '.join(sorted(common)) or '–'}\n")


# ---------- Part 2: sentence clustering ----------

def split_sentences(text):
    """Split after . ! or ? followed by a space."""
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) >= 2]


def part2(train, out):
    out.append("# Sentence clusters (TF-IDF + k-means, train split)\n")
    out.append(f"{N_CLUSTERS} clusters per genre. Listed: clusters with at least 30 sentences where at least "
               "90 % of the sentences come from one class. AI share is weighted so that the 3 AI texts per "
               "source count as much as the 1 human text.\n")
    for genre in GENRES:
        sentences, is_ai = [], []
        for r in train:
            if r["genre"] == genre:
                for s in split_sentences(r["text"]):
                    sentences.append(s)
                    is_ai.append(r["label"] == "ai")
        is_ai = np.array(is_ai)

        X = TfidfVectorizer(min_df=3).fit(sentences)
        vectors = X.transform(sentences)
        kmeans = KMeans(n_clusters=N_CLUSTERS, random_state=42, n_init=10).fit(vectors)
        terms = X.get_feature_names_out()

        out.append(f"\n## {genre}: {len(sentences)} sentences\n")
        rows = []
        for c in range(N_CLUSTERS):
            members = np.where(kmeans.labels_ == c)[0]
            ai, human = is_ai[members].sum(), (~is_ai[members]).sum()
            ai_share = (ai / 3) / (ai / 3 + human)               # 3 AI texts per human text
            top_terms = [terms[i] for i in np.argsort(kmeans.cluster_centers_[c])[::-1][:6]]
            examples = [sentences[i] for i in members[:3]]
            rows.append((ai_share, len(members), top_terms, examples))

        for ai_share, size, top_terms, examples in sorted(rows, key=lambda r: -r[0]):
            if size >= 30 and (ai_share >= 0.9 or ai_share <= 0.1):
                side = "AI" if ai_share >= 0.9 else "HUMAN"
                out.append(f"### {side}: {ai_share:.0%} AI, {size} sentences — top terms: {', '.join(top_terms)}")
                for e in examples:
                    out.append(f"- {e[:160]}")
                out.append("")
        mixed = sum(1 for a, s, _, _ in rows if 0.1 < a < 0.9)
        out.append(f"*{mixed} of {N_CLUSTERS} clusters are mixed (between 10 % and 90 % AI).*\n")


def main():
    train = load_train()
    Path("data/results").mkdir(parents=True, exist_ok=True)
    for name, part in [("top_features.md", part1), ("sentence_clusters.md", part2)]:
        out = []
        part(train, out)
        Path(f"data/results/{name}").write_text("\n".join(out) + "\n", encoding="utf-8")
        print(f"Wrote data/results/{name}")


if __name__ == "__main__":
    main()
