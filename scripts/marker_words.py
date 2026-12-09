"""Which words separate AI text from human text? Log-odds ratio with an informative prior
(Monroe, Colaresi & Quinn 2008, "Fightin' Words"). Train split only.

z > 0: more common in AI text, z < 0: more common in human text.
Output: data/results/marker_words.md (top 20 per list, with an empty label column to fill in by hand)
Run from the Projekt folder:  python3 scripts/marker_words.py
"""
import json
import math
import re
from collections import Counter


def z_score(ai, human, n_ai, n_human):
    """ai/human = how often the word occurs; n_ai/n_human = total words in each group."""
    prior = ai + human                  # pseudo-count: how common the word is overall
    n_prior = n_ai + n_human            # sum of all pseudo-counts
    log_odds_ai = math.log((ai + prior) / (n_ai + n_prior - ai - prior))
    log_odds_human = math.log((human + prior) / (n_human + n_prior - human - prior))
    delta = log_odds_ai - log_odds_human
    return delta / math.sqrt(1 / (ai + prior) + 1 / (human + prior))


data = [json.loads(line) for line in open("data/dataset.jsonl", encoding="utf-8")]
out = ["# Marker words (log-odds ratio, Monroe et al. 2008), train split",
       "% AI / % human = share of texts that contain the word."]

for genre in ["riksdag", "abstract"]:
    for group in ["gemini gemma mistral", "gemini", "gemma", "mistral"]:   # first = all AI texts together
        texts = {"ai": [], "human": []}
        for r in data:
            if r["genre"] == genre and r["split"] == "train" and r["generator"] in group.split() + ["human"]:
                texts[r["label"]].append(re.findall(r"\w+", r["text"].lower()))
        count = {k: Counter(w for t in texts[k] for w in t) for k in texts}         # word counts
        in_texts = {k: Counter(w for t in texts[k] for w in set(t)) for k in texts}  # texts containing the word
        n = {k: sum(count[k].values()) for k in texts}
        z = {w: z_score(count["ai"][w], count["human"][w], n["ai"], n["human"]) for w in count["ai"] | count["human"]}

        ranked = sorted(z, key=z.get, reverse=True)
        for side, words in [("towards AI", ranked[:20]), ("towards human", ranked[::-1][:20])]:
            out += [f"\n## {genre} – human vs {group} – {side}\n",
                    "| word | z | % AI | % human | label |", "|---|---|---|---|---|"]
            for w in words:
                pct = {k: 100 * in_texts[k][w] / len(texts[k]) for k in texts}
                out.append(f"| {w} | {z[w]:+.1f} | {pct['ai']:.0f} | {pct['human']:.0f} |  |")

open("data/results/marker_words.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("Wrote data/results/marker_words.md")
