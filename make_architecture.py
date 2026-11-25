"""System architecture diagram for ma'am's requested format."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = "_ppt_tmp/architecture.png"

fig, ax = plt.subplots(figsize=(10, 12))
ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.axis("off")


def box(x, y, w, h, text, fc="#EAF1F9", ec="#0B5CAD", fs=11, bold=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                       linewidth=1.6, edgecolor=ec, facecolor=fc)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal", color="#0B3D66")
    return (x + w / 2, y, y + h)


def arrow(top_center, bottom_top, color="#43637f"):
    ax.add_patch(FancyArrowPatch((top_center[0], top_center[1]),
                                 (top_center[0], bottom_top),
                                 arrowstyle="-|>", mutation_scale=14,
                                 lw=1.8, color=color))


c = box(2.5, 11.0, 5.0, 0.7, "MovieLens Dataset (100K / 1M)", bold=True)
arrow(c, 10.6)
c = box(2.5, 9.9, 5.0, 0.7, "Data Cleaning & Preprocessing\n(rating >= 4 / all 1-5 for MAE)")
arrow(c, 9.3)
c = box(2.5, 8.6, 5.0, 0.7, "User-Movie Interaction Matrix")
arrow(c, 8.0)
c = box(2.5, 7.3, 5.0, 0.7, "Train / Validation / Test Split\n(temporal leave-one-out)")
arrow(c, 6.7)

# model box
mx, my, mw, mh = 1.0, 4.7, 8.0, 1.7
ax.add_patch(FancyBboxPatch((mx, my), mw, mh, boxstyle="round,pad=0.08",
                            linewidth=2, edgecolor="#2E8B57", facecolor="#F4FBF6"))
ax.text(mx + mw / 2, my + mh - 0.25, "Recommendation Models", ha="center",
        fontsize=12, fontweight="bold", color="#1E6B40")
models = [["Popularity", "User-KNN", "Item-KNN"],
          ["SVD", "Hybrid", "ALS"],
          ["SASRec", "BERT4Rec", "LightGCN"]]
for ri, row in enumerate(models):
    for ci, name in enumerate(row):
        bx = mx + 0.35 + ci * 2.6
        by = my + 0.95 - ri * 0.45
        ax.add_patch(FancyBboxPatch((bx, by), 2.3, 0.36, boxstyle="round,pad=0.03",
                                    linewidth=0.9, edgecolor="#7FB895", facecolor="white"))
        ax.text(bx + 1.15, by + 0.18, name, ha="center", va="center",
                fontsize=9.5, color="#0B3D66")
arrow((5.0, my), 4.2)
c = box(3.0, 3.5, 4.0, 0.7, "Top-N Recommendation (k=10)", bold=True)
arrow(c, 2.9)
c = box(2.0, 2.2, 6.0, 0.7, "Evaluation\nHR@10 | NDCG@10 | MRR@10 | Precision@10 | Coverage | AvgPop | Tail%",
       fc="#FFF6EC", ec="#E07B39", fs=10)
arrow(c, 1.6)
c = box(2.5, 0.9, 5.0, 0.7, "Debiasing / CDR Re-ranking\n(lambda chosen on validation)",
       fc="#F3EDFA", ec="#8E44AD", fs=10.5)
ax.text(5.0, 0.45, "Final Recommendation", ha="center", va="center",
        fontsize=12, fontweight="bold", color="#0B3D66")
ax.add_patch(FancyArrowPatch((5.0, 0.9), (5.0, 0.62), arrowstyle="-|>",
                             mutation_scale=14, lw=1.8, color="#43637f"))
ax.set_title("System Architecture — Personalized Movie Recommendation",
             fontsize=15, fontweight="bold", color="#0B3D66", pad=12)
fig.tight_layout()
fig.savefig(OUT, dpi=170)
print("saved", OUT)
