"""Methodology flowchart PNG for ma'am's format."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(12, 5))
ax.set_xlim(0, 12); ax.set_ylim(0, 5); ax.axis("off")
steps = [
    "MovieLens\nraw ratings",
    "Preprocess\n(rating >= 4)",
    "Temporal\nsplit",
    "Train models\n(9 algorithms)",
    "Validation-only\ntuning (grid)",
    "Test once\n(k=10 full sort)",
    "Metrics +\nbootstrap",
    "CDR debias\n(val lambda)",
]
colors = ["#EAF1F9", "#EAF1F9", "#EAF1F9", "#E8F5EC", "#FFF6EC", "#FFF6EC", "#F3EDFA", "#F3EDFA"]
x0, w, gap = 0.3, 1.25, 0.2
for i, s in enumerate(steps):
    x = x0 + i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, 1.7), w, 1.3, boxstyle="round,pad=0.05",
                                linewidth=1.5, edgecolor="#0B5CAD", facecolor=colors[i]))
    ax.text(x + w/2, 2.35, s, ha="center", va="center", fontsize=9, color="#0B3D66")
    if i < len(steps)-1:
        ax.add_patch(FancyArrowPatch((x+w, 2.35), (x+w+gap, 2.35),
                                     arrowstyle="-|>", mutation_scale=12, lw=1.6, color="#43637f"))
ax.set_title("Methodology Flowchart", fontsize=14, fontweight="bold", color="#0B3D66")
fig.tight_layout(); fig.savefig("_ppt_tmp/methodology.png", dpi=170)
print("saved")
