"""Figure 3: deletion test on 50-word excerpts. Share of AI texts caught (TPR at the dev-calibrated threshold)
when words are deleted from the test texts: nothing, 40 frequency-matched random words (control; whisker =
min-max over 3 draws), the llm-style marker words, or the 20 AI marker words. One column of the ACL template.

Run from the Projekt folder:  python3 scripts/fig_deletion.py  -> figures/deletion.pdf (+ .png preview)
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

CONDITIONS = [("original", "nothing\ndeleted"), ("random", "40 random\nwords"),
              ("label_llm-style", "llm-style\nmarkers"), ("ai_markers", "20 AI\nmarkers")]
DETECTORS = {"nb": ("NB", "#257de0"), "lr": ("LR", "#f47230"), "bert": ("BERT", "#00b894")}

rows = [r for path in ["data/results/deletion_results_classic.csv", "data/results/deletion_results_bert.csv"]
        for r in csv.DictReader(open(path, encoding="utf-8")) if r["length"] == "50"]


def tpr(detector, genre, condition):
    """Mean TPR over the 3x3 generator pairs."""
    return np.mean([float(r["tpr"]) for r in rows
                    if r["detector"] == detector and r["genre"] == genre and r["condition"] == condition])


plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 7.5, "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5})
fig, axes = plt.subplots(2, 1, figsize=(3.03, 2.9), sharex=True)
x = np.arange(len(CONDITIONS))
width = 0.26
for ax, genre in zip(axes, ["riksdag", "abstract"]):
    for i, (det, (name, color)) in enumerate(DETECTORS.items()):
        values, low, high = [], [], []
        for cond, _ in CONDITIONS:
            if cond == "random":
                draws = [tpr(det, genre, f"random_{k}") for k in (1, 2, 3)]
                values.append(np.mean(draws))
                low.append(np.mean(draws) - min(draws))
                high.append(max(draws) - np.mean(draws))
            else:
                values.append(tpr(det, genre, cond))
                low.append(0)
                high.append(0)
        pos = x + (i - 1) * width
        ax.bar(pos, values, width=width - 0.03, color=color, label=name, zorder=2)
        ax.errorbar(pos[1], values[1], yerr=[[low[1]], [high[1]]], color="#333333", linewidth=0.6, capsize=1.5, zorder=3)
        ax.text(pos[3], values[3] + 0.02, f"{values[3]:.2f}", ha="center", va="bottom", fontsize=5.5)
    ax.set_title("Riksdag speeches" if genre == "riksdag" else "Thesis abstracts", fontsize=7.5, pad=3)
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_ylabel("AI texts caught")
    ax.grid(axis="y", linewidth=0.3, color="#dddddd", zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
axes[1].set_xticks(x, [label for _, label in CONDITIONS])
for ax in axes:
    ax.tick_params(axis="x", length=0)
axes[0].legend(loc="upper center", ncol=3, frameon=False, fontsize=6.5, bbox_to_anchor=(0.5, 1.42),
               handlelength=1.2, columnspacing=1.0)
fig.tight_layout(h_pad=0.8)

Path("figures").mkdir(exist_ok=True)
fig.savefig("figures/deletion.pdf", bbox_inches="tight")
fig.savefig("figures/deletion.png", dpi=300, bbox_inches="tight")
print("Wrote figures/deletion.pdf and figures/deletion.png")
