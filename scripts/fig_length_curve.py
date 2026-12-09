"""Figure 2: share of AI texts caught (TPR at the dev-calibrated threshold) against text length,
seen vs unseen generator, for NB, LR and BERT. Sized for one column of the ACL template (3.03 in).

Run from the Projekt folder:  python3 scripts/fig_length_curve.py  -> figures/length_curve.pdf (+ .png preview)
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

LENGTHS = ["25", "50", "100", "200", "full"]
DETECTORS = {"nb": ("NB", "#257de0", "o"), "lr": ("LR", "#f47230", "s"), "bert": ("BERT", "#00b894", "^")}


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


# One list of rows with the same columns: detector, genre, length, seed, seen, tpr
rows = []
for r in read("data/results/classic_length_results.csv") + read("data/results/bert_length_results.csv"):
    rows.append((r["detector"], r["genre"], r["n_words"], r.get("seed", "0"), r["train_gen"] == r["test_gen"], float(r["tpr"])))
for r in read("data/results/classic_results.csv") + read("data/results/bert_results.csv"):
    if r["train_genre"] == r["test_genre"]:          # full texts, same genre (E1/E2)
        rows.append((r["detector"], r["train_genre"], "full", r.get("seed", "0"), r["train_gen"] == r["test_gen"], float(r["tpr"])))


def mean_and_sd(detector, genre, length, seen):
    """Mean TPR over generator pairs; sd over seeds (0 when there is only one seed)."""
    per_seed = {}
    for d, g, n, seed, s, tpr in rows:
        if (d, g, n, s) == (detector, genre, length, seen):
            per_seed.setdefault(seed, []).append(tpr)
    means = [np.mean(v) for v in per_seed.values()]
    return np.mean(means), np.std(means)


plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 7.5, "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5})
fig, axes = plt.subplots(1, 2, figsize=(3.03, 2.0), sharey=True)
x = np.arange(len(LENGTHS))
for ax, genre in zip(axes, ["riksdag", "abstract"]):
    for det, (name, color, marker) in DETECTORS.items():
        for seen, style in [(True, "-"), (False, "--")]:
            stats = [mean_and_sd(det, genre, n, seen) for n in LENGTHS]
            ax.errorbar(x, [m for m, _ in stats], yerr=[s for _, s in stats], color=color, marker=marker,
                        markersize=3.5, linestyle=style, linewidth=1.2, capsize=1.5, elinewidth=0.6,
                        markerfacecolor=color if seen else "white", markeredgewidth=0.8)
    ax.set_title("Riksdag speeches" if genre == "riksdag" else "Thesis abstracts", fontsize=7.5)
    ax.set_xticks(x, LENGTHS)
    ax.set_xlabel("Words per text")
    ax.set_ylim(0.55, 1.02)
    ax.grid(axis="y", linewidth=0.3, color="#dddddd")
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("AI texts caught (TPR)")

# Legend: colour + marker = detector, line style = seen/unseen generator
handles = [plt.Line2D([], [], color=c, marker=m, markersize=3.5, linewidth=1.2) for _, c, m in DETECTORS.values()]
handles += [plt.Line2D([], [], color="#666666", linestyle="-", marker="o", markersize=3.5, linewidth=1.2),
            plt.Line2D([], [], color="#666666", linestyle="--", marker="o", markerfacecolor="white", markersize=3.5, linewidth=1.2)]
labels = [n for n, _, _ in DETECTORS.values()] + ["seen generator", "unseen generator"]
fig.legend(handles, labels, loc="upper center", ncol=5, frameon=False, fontsize=6.5,
           handlelength=1.8, columnspacing=0.8, handletextpad=0.4, bbox_to_anchor=(0.53, 1.02))
fig.tight_layout(rect=(0, 0, 1, 0.94), w_pad=0.6)

Path("figures").mkdir(exist_ok=True)
fig.savefig("figures/length_curve.pdf", bbox_inches="tight")
fig.savefig("figures/length_curve.png", dpi=300, bbox_inches="tight")
print("Wrote figures/length_curve.pdf and figures/length_curve.png")
