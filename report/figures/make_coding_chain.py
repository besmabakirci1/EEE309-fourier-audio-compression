"""Draw Figure 1 of the report (coding chain).  python report/figures/make_coding_chain.py"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

rows = [["WAV file", "Mono,\nscaled to [−1, 1]", "Blocks of\nN = 1024 samples", "Analysis\nwindow*", "DFT"],
        ["Keep K largest,\nset rest to 0", "Inverse DFT", "Synthesis window,\noverlap-add*", "Cut to\ninput length", "WAV file\nand SNR"]]
fig, ax = plt.subplots(figsize=(10, 3.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 3.2); ax.axis("off")
w, h, xs = 1.6, 0.85, [0.2 + i * 2.0 for i in range(5)]
ys = [2.05, 0.45]
for r, (y, labels) in enumerate(zip(ys, rows)):
    order = range(5) if r == 0 else range(5)
    for i, lab in enumerate(labels):
        x = xs[i]
        dashed = lab.endswith("*")
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc="white", ec="black", lw=1.2, ls="--" if dashed else "-"))
        ax.text(x + w / 2, y + h / 2, lab.rstrip("*"), ha="center", va="center", fontsize=10)
        if i < 4:
            ax.annotate("", xy=(xs[i + 1], y + h / 2), xytext=(x + w, y + h / 2),
                        arrowprops=dict(arrowstyle="->", lw=1.2))
ax.annotate("", xy=(xs[0] + w / 2, ys[1] + h), xytext=(xs[4] + w / 2, ys[0]),
            arrowprops=dict(arrowstyle="->", lw=1.2, connectionstyle="angle,angleA=-90,angleB=180,rad=0"))
ax.text(10, 0.05, "Dashed: only with 50 % overlap (sqrt-Hann windows)", ha="right", fontsize=9, style="italic")
out = Path(__file__).with_name("coding_chain.png")
fig.savefig(out, dpi=200, bbox_inches="tight"); print(out)
