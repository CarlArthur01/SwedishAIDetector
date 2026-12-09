"""Figure 1: how the dataset is built. One column of the ACL template.

Run from the Projekt folder:  python3 scripts/fig_pipeline.py  -> figures/pipeline.pdf (+ .png preview)
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 6.8})
fig, ax = plt.subplots(figsize=(3.03, 2.25))
ax.set_xlim(0, 106)
ax.set_ylim(0, 74)
ax.axis("off")

HUMAN, AI, NEUTRAL = "#dce9f8", "#d6f2ea", "#eeeeee"     # light tints of the figure colours


def box(x, y, w, h, text, color, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5",
                                facecolor=color, edgecolor="#555555", linewidth=0.5))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontweight="bold" if bold else "normal",
            linespacing=1.15)


def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=6,
                                 color="#555555", linewidth=0.6, shrinkA=0, shrinkB=0))


# Row 1: human sources
box(1, 58, 46, 14, "Riksdag speeches\n2017–2020, 495 texts\n(62 per party)", HUMAN)
box(53, 58, 46, 14, "DiVA thesis abstracts\n2018, 500 texts\n(28 universities)", HUMAN)

# Row 2: prompt from metadata
box(8, 39, 84, 12, "Instruction prompt from metadata\nparty, topic, length | title, keywords, length", NEUTRAL)
arrow(24, 58, 30, 51.6)
arrow(76, 58, 70, 51.6)

# Row 3: three generators
for i, name in enumerate(["Gemini 3.5\nFlash-Lite (API)", "Gemma 4 12B\n(local)", "Mistral Small\n3.2 24B (local)"]):
    x = 1 + i * 33.5
    box(x, 20, 30, 12, name, AI)
    arrow(50, 39, x + 15, 32.6)

# Row 4: cleaning and splits (human texts go straight here)
box(1, 1, 98, 12, "Same cleaning for both classes\nSplit 70/15/15 per source text, fixed before generation", NEUTRAL)
for i in range(3):
    arrow(16 + i * 33.5, 20, 16 + i * 33.5, 13.6)
ax.annotate("", xy=(99.4, 7), xytext=(102.5, 7), arrowprops=dict(arrowstyle="-|>", color="#555555",
            linewidth=0.6, mutation_scale=6, linestyle=(0, (2, 1.5))))
ax.plot([99.4, 102.5, 102.5], [65, 65, 7], color="#555555", linewidth=0.6, linestyle=(0, (2, 1.5)))
ax.text(103.3, 36, "human texts", rotation=90, ha="left", va="center", fontsize=6, color="#555555")

Path("figures").mkdir(exist_ok=True)
fig.savefig("figures/pipeline.pdf", bbox_inches="tight")
fig.savefig("figures/pipeline.png", dpi=300, bbox_inches="tight")
print("Wrote figures/pipeline.pdf and figures/pipeline.png")
