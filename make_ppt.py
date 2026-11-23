"""Generate a 15-slide PowerPoint explaining the project from zero to advanced."""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = pathlib.Path(__file__).resolve().parent
TMP = BASE / "_ppt_tmp"
TMP.mkdir(exist_ok=True)

NAVY = RGBColor(0x0B, 0x3D, 0x66)
BLUE = RGBColor(0x0B, 0x5C, 0xAD)
ORANGE = RGBColor(0xE0, 0x7B, 0x39)
GREEN = RGBColor(0x2E, 0x8B, 0x57)
PURPLE = RGBColor(0x8E, 0x44, 0xAD)
GREY = RGBColor(0x55, 0x55, 0x55)
LIGHT = RGBColor(0xEA, 0xF1, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

ACC = ["#0b5cad", "#e07b39", "#2e8b57", "#8e44ad", "#c0392b", "#16a085", "#d68910", "#5d6d7e", "#7f8c8d"]


# --------------------------------------------------------------------------- #
# Charts
# --------------------------------------------------------------------------- #
def chart_accuracy(path):
    names = ["SASRec", "BERT4Rec", "ALS", "LightGCN", "UserKNN", "Hybrid", "SVD", "ItemKNN", "Popularity"]
    hr = [0.1316, 0.1139, 0.0888, 0.1001, 0.0945, 0.0892, 0.0892, 0.0743, 0.0584]
    nd = [0.0579, 0.0557, 0.0438, 0.0491, 0.0427, 0.0410, 0.0404, 0.0359, 0.0282]
    x = np.arange(len(names)); w = 0.38
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(x - w/2, hr, w, label="HR@10", color="#0b5cad")
    ax.bar(x + w/2, nd, w, label="NDCG@10", color="#e07b39")
    ax.set_xticks(x); ax.set_xticklabels(names, rotation=20, ha="right", fontsize=9)
    ax.set_ylabel("Score"); ax.set_title("ML-100K accuracy (frozen protocol, 3-seed means)")
    ax.legend(); ax.grid(axis="y", alpha=0.3); fig.tight_layout()
    fig.savefig(path, dpi=160); plt.close(fig)


def chart_beyond(path):
    names = ["SASRec", "BERT4Rec", "ALS", "LightGCN", "UserKNN", "Hybrid", "SVD", "ItemKNN", "Popularity"]
    cov = [0.4814, 0.3833, 0.4112, 0.0767, 0.2122, 0.2232, 0.2764, 0.0968, 0.0442]
    pop = [135.64, 151.00, 147.28, 291.65, 211.54, 188.24, 174.40, 262.72, 311.99]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(np.arange(len(names)), cov, color="#2e8b57")
    ax.set_xticks(np.arange(len(names))); ax.set_xticklabels(names, rotation=20, ha="right", fontsize=9)
    ax.set_ylabel("Catalogue coverage@10", color="#2e8b57")
    ax.set_title("Beyond accuracy: coverage (higher = better)")
    ax2 = ax.twinx()
    ax2.plot(np.arange(len(names)), pop, "o-", color="#c0392b", lw=2)
    ax2.set_ylabel("Average popularity@10 (lower = better)", color="#c0392b")
    ax.grid(axis="y", alpha=0.3); fig.tight_layout()
    fig.savefig(path, dpi=160); plt.close(fig)


def chart_pareto(path):
    fig, ax = plt.subplots(figsize=(9, 4.2))
    data = {
        "SASRec": [(132.35, 0.0621), (130.18, 0.0582), (128.81, 0.0616), (124.47, 0.0580)],
        "BERT4Rec": [(151.00, 0.0545), (149.29, 0.0550)],
        "LightGCN": [(291.65, 0.0486), (253.04, 0.0491), (288.12, 0.0489)],
    }
    for i, (name, pts) in enumerate(data.items()):
        xs, ys = zip(*sorted(pts))
        ax.plot(xs, ys, "o-", color=ACC[i], label=name, lw=2)
    ax.set_xlabel("Average popularity@10 (lower = less bias)")
    ax.set_ylabel("NDCG@10")
    ax.set_title("CDR accuracy ↔ popularity-bias frontier (λ from validation)")
    ax.legend(); ax.grid(alpha=0.3); fig.tight_layout()
    fig.savefig(path, dpi=160); plt.close(fig)


def chart_seeds(path):
    models = ["SASRec", "BERT4Rec", "LightGCN"]
    means = [0.0579, 0.0557, 0.0491]
    stds = [0.0009, 0.0008, 0.0029]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.bar(models, means, yerr=stds, capsize=6, color=["#0b5cad", "#e07b39", "#2e8b57"])
    ax.set_ylabel("NDCG@10"); ax.set_title("3-seed mean ± std (full-grid configs)")
    ax.grid(axis="y", alpha=0.3); fig.tight_layout()
    fig.savefig(path, dpi=160); plt.close(fig)


chart_accuracy(TMP / "acc.png")
chart_beyond(TMP / "bey.png")
chart_pareto(TMP / "pareto.png")
chart_seeds(TMP / "seeds.png")

# --------------------------------------------------------------------------- #
# Presentation helpers
# --------------------------------------------------------------------------- #
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_slide():
    return prs.slides.add_slide(BLANK)


def bg(slide, color=WHITE):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def rect(slide, x, y, w, h, color, line=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
    return sh


def text(slide, x, y, w, h, s, size=18, bold=False, color=NAVY,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Calibri"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = s
    r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    r.font.name = font
    return tb


def bullets(slide, x, y, w, h, items, size=17, color=NAVY, gap=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(size); p.font.color.rgb = color
        p.space_after = Pt(gap)
    return tb


def title(slide, t, sub=None):
    rect(slide, 0, 0, 13.333, 1.05, NAVY)
    text(slide, 0.55, 0.18, 12.2, 0.7, t, 26, True, WHITE)
    if sub:
        text(slide, 0.58, 0.74, 12.0, 0.28, sub, 12, False, RGBColor(0xCF, 0xE0, 0xF0))
    rect(slide, 0, 7.18, 13.333, 0.32, LIGHT)
    text(slide, 0.55, 7.2, 9, 0.25, "MovieLens recommender study · ICDM 2027 preparation", 9, False, GREY)


def table(slide, x, y, w, headers, rows, col_widths=None, fs=12, hfs=12):
    nr, nc = len(rows) + 1, len(headers)
    shape = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(0.36 * nr))
    t = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            t.columns[i].width = Inches(cw)
    for j, htext in enumerate(headers):
        c = t.cell(0, j); c.text = htext
        c.fill.solid(); c.fill.fore_color.rgb = BLUE
        for p in c.text_frame.paragraphs:
            p.font.size = Pt(hfs); p.font.bold = True; p.font.color.rgb = WHITE
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = str(val)
            c.fill.solid(); c.fill.fore_color.rgb = LIGHT if i % 2 == 0 else WHITE
            for p in c.text_frame.paragraphs:
                p.font.size = Pt(fs); p.font.color.rgb = NAVY
    return t


def image(slide, path, x, y, w, h):
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


# --------------------------------------------------------------------------- #
# Slides
# --------------------------------------------------------------------------- #
# 1 — Title
s = add_slide(); bg(s, NAVY)
rect(s, 0, 0, 13.333, 0.25, ORANGE)
text(s, 0.9, 1.5, 11.5, 1.0, "Comparative Analysis of Machine Learning Techniques\nfor Personalized Movie Recommendation", 34, True, WHITE)
text(s, 0.9, 3.0, 11.0, 0.6, "From classical baselines to deep recommenders and debiasing", 20, False, RGBColor(0xCF, 0xE0, 0xF0))
rect(s, 0.9, 4.0, 4.2, 0.06, ORANGE)
text(s, 0.9, 4.4, 11.5, 1.2,
     "Frozen temporal protocol · 5 required algorithms + ALS + 3 deep models\n"
     "3 seeds · paired bootstrap · beyond-accuracy metrics · CDR debiasing", 16, False, WHITE)
text(s, 0.9, 6.3, 11.0, 0.5, "ICDM 2027 preparation · Private repo: github.com/vivek-vibhuti/movielens-recsys-study",
     13, False, RGBColor(0xA8, 0xC4, 0xDE))

# 2 — Motivation
s = add_slide(); title(s, "1. Why recommendation?", "Information overload → the need for personalised ranking")
bullets(s, 0.7, 1.4, 5.8, 5.4, [
    "Online catalogues far exceed what a user can inspect (MovieLens-1M: ~1M ratings over 3,700 films).",
    "Information overload makes it hard to find items a user will actually enjoy.",
    "Recommender systems model preferences from past behaviour and rank unseen items.",
    "Machine learning supplies models: neighbourhood, matrix factorisation, deep sequential and graph models.",
    "Accuracy alone is insufficient: popularity bias can crowd out the long tail.",
], size=17)
rect(s, 6.9, 1.5, 5.6, 4.9, LIGHT)
text(s, 7.2, 1.8, 5.0, 0.5, "Research questions", 20, True, NAVY)
bullets(s, 7.2, 2.5, 5.0, 3.6, [
    "How do classical and deep models compare under one identical protocol?",
    "Do deep models also reduce popularity bias?",
    "Can a post-hoc re-ranker improve fairness at no accuracy cost?",
    "How much do conclusions depend on the random seed?",
], size=15)

# 3 — Contributions
s = add_slide(); title(s, "2. Contributions & scope", "What this project adds")
bullets(s, 0.7, 1.4, 6.0, 5.4, [
    "One frozen temporal leave-one-out protocol across all 9 models, implemented twice (scratch + RecBole).",
    "All five required algorithms (Popularity, User-KNN, Item-KNN, SVD, Hybrid) + ALS + SASRec/BERT4Rec/LightGCN.",
    "Full 4-point validation-only hyperparameter grids; test evaluated once per model.",
    "Beyond-accuracy metrics: coverage, average popularity, tail percentage; plus Precision@10 and a MAE/RMSE track.",
    "Novel contribution: Calibrated Debiasing Re-ranking (CDR) with validation-selected λ, do-no-harm rule, Pareto frontier and paired bootstrap.",
], size=16)
rect(s, 7.1, 1.5, 5.5, 4.8, RGBColor(0xFD, 0xF3, 0xEA))
text(s, 7.4, 1.8, 5.0, 0.5, "Honest positioning", 19, True, ORANGE)
bullets(s, 7.4, 2.45, 4.9, 3.5, [
    "CDR is a post-hoc inverse-propensity re-ranker in the Steck (2018) / Yang (2018) lineage.",
    "Novelty is the packaging: do-no-harm selection, Pareto, ablations, significance.",
    "We report negative results (tuned BERT4Rec < default; ALS seed-0 was lucky).",
], size=15)

# 4 — Protocol
s = add_slide(); title(s, "3. Frozen evaluation protocol", "The same split, masks and cut-off everywhere")
table(s, 0.7, 1.4, 11.9,
      ["Choice", "Setting", "Why it matters"],
      [["Feedback", "implicit, rating ≥ 4 (main track)", "standard MovieLens implicit protocol"],
       ["Split", "per-user temporal leave-one-out", "predict the NEXT item, not a random one"],
       ["Train / Valid / Test", "all but last 2 / 2nd-last / last", "no future leakage"],
       ["Ties", "broken by item id", "reproducible"],
       ["Ranking", "full sort, seen items masked, k=10", "no negative-sampling shortcut"],
       ["Tuning", "validation only; test touched once", "unbiased comparison"],
       ["Secondary track", "all ratings 1–5 → MAE / RMSE", "rating prediction question"]],
      col_widths=[2.4, 4.6, 4.9], fs=13)
rect(s, 0.7, 5.9, 11.9, 0.9, LIGHT)
text(s, 0.95, 6.1, 11.4, 0.5,
     "Sanity check: the split is implemented independently in recsys_eval.py and in RecBole config (LS: valid_and_test, order: TO, mode: full).",
     14, False, NAVY)

# 5 — Datasets
s = add_slide(); title(s, "4. Datasets & preprocessing", "MovieLens 100K and 1M")
table(s, 0.7, 1.4, 11.9,
      ["Dataset", "Raw ratings", "After ≥4", "Users", "Items", "Use in study"],
      [["ML-100K", "100,000", "55,375", "942", "1,447", "headline dataset, full analysis"],
       ["ML-1M", "1,000,209", "575,281", "6,038", "3,700", "secondary deep comparison"]],
      col_widths=[1.8, 2.0, 1.9, 1.6, 1.6, 3.0], fs=13)
bullets(s, 0.7, 3.4, 5.6, 3.4, [
    "Implicit matrix: 1 where rating ≥ 4, sparse CSR.",
    "Popularity counts from TRAIN split only (RecBole definition).",
    "Ratings ≥ 4 raise ALS NDCG from ~0.083 to 0.100 vs using all ratings.",
    "MAE/RMSE secondary track keeps all ratings 1–5.",
], size=15)
rect(s, 6.7, 3.4, 5.9, 3.2, LIGHT)
text(s, 7.0, 3.65, 5.4, 0.4, "Temporal split example (one user)", 16, True, NAVY)
text(s, 7.0, 4.2, 5.4, 2.0,
     "t1 … t(n-2)  →  TRAIN\nt(n-1)      →  VALIDATION\nt(n)        →  TEST\n\nUser order is identical for every model.",
     15, False, NAVY)

# 6 — Algorithms
s = add_slide(); title(s, "5. Algorithms covered", "Required methods + strong deep baselines")
table(s, 0.7, 1.4, 11.9,
      ["Family", "Method", "Implementation", "Tuned on"],
      [["Baseline", "Popularity", "global train count, masked", "—"],
       ["Neighbourhood", "User-KNN", "cosine + shrinkage, top-k", "k (val)"],
       ["Neighbourhood", "Item-KNN", "cosine + shrinkage, top-k", "k (val)"],
       ["Latent factor", "SVD (PureSVD)", "truncated SVD of binary matrix", "rank (val)"],
       ["Hybrid", "Hybrid", "z-scored ItemKNN + SVD blend", "α (val)"],
       ["Implicit MF", "ALS", "Hu et al. confidence-weighted MF", "α, λ (val)"],
       ["Sequential", "SASRec", "unidirectional self-attention", "4-point grid"],
       ["Sequential", "BERT4Rec", "bidirectional masked-item Transformer", "4-point grid"],
       ["Graph", "LightGCN", "bipartite graph convolution", "4-point grid"]],
      col_widths=[2.0, 2.0, 5.4, 2.5], fs=12)

# 7 — Metrics
s = add_slide(); title(s, "6. Metrics: accuracy, bias, and rating error", "Three complementary views")
rect(s, 0.7, 1.4, 3.8, 4.9, LIGHT)
text(s, 0.95, 1.7, 3.3, 0.4, "Accuracy (ranking)", 17, True, BLUE)
bullets(s, 0.95, 2.3, 3.3, 3.5, ["HR@10", "NDCG@10", "MRR@10", "Precision@10"], size=16)
rect(s, 4.7, 1.4, 4.2, 4.9, RGBColor(0xFD, 0xF3, 0xEA))
text(s, 4.95, 1.7, 3.7, 0.4, "Beyond accuracy", 17, True, ORANGE)
bullets(s, 4.95, 2.3, 3.7, 3.5, ["ItemCoverage@10", "AveragePopularity@10", "TailPercentage@10", "paired bootstrap on coverage"], size=15)
rect(s, 9.1, 1.4, 3.5, 4.9, RGBColor(0xEE, 0xF7, 0xF0))
text(s, 9.35, 1.7, 3.0, 0.4, "Rating prediction", 17, True, GREEN)
bullets(s, 9.35, 2.3, 3.0, 3.5, ["MAE", "RMSE", "all ratings 1–5", "separate track"], size=16)
text(s, 0.7, 6.5, 11.9, 0.5,
     "Key insight: a model can be accurate and still highly popularity-biased — the metrics must be reported separately.",
     15, True, NAVY)

# 8 — Setup
s = add_slide(); title(s, "7. Experimental setup & reproducibility", "Hardware, grids, seeds, environment")
table(s, 0.7, 1.4, 5.8, ["Item", "Setting"],
      [["CPU", "Intel i5-13500HX (20 logical)"],
       ["GPU", "RTX 4050 6 GB (CUDA venv)"],
       ["PyTorch", "2.5.1+cu121 (GPU), 2.15.0+cpu (base)"],
       ["RecBole", "1.2.1 + 5 compatibility patches"],
       ["Grid", "4 validation points per model"],
       ["Seeds", "2026 / 2027 / 2028"],
       ["Bootstrap", "10,000 resamples (model comparison)"]],
      col_widths=[2.0, 3.8], fs=12)
rect(s, 6.8, 1.4, 5.8, 4.9, LIGHT)
text(s, 7.1, 1.7, 5.2, 0.4, "Reproducibility artifacts", 17, True, NAVY)
bullets(s, 7.1, 2.3, 5.2, 3.6, [
    "14 scripts (pipeline from raw data to report)",
    "apply_recbole_patches.py — idempotent patcher",
    "requirements.txt + GPU_SETUP.md",
    "Private GitHub repo + SUBMISSION_PACKAGE",
    "11 unified tables and 3 SVG figures",
], size=15)

# 9 — Accuracy results
s = add_slide(); title(s, "8. Results — accuracy", "SASRec leads; classical ALS is a strong reference")
image(s, TMP / "acc.png", 0.6, 1.35, 8.6, 3.9)
rect(s, 9.4, 1.4, 3.3, 4.6, LIGHT)
text(s, 9.65, 1.7, 2.9, 0.4, "ML-100K (3-seed)", 16, True, NAVY)
bullets(s, 9.65, 2.25, 2.85, 3.3, [
    "SASRec 0.1316 / 0.0579",
    "BERT4Rec 0.1139 / 0.0557",
    "LightGCN 0.1001 / 0.0491",
    "ALS 0.0888 / 0.0438",
    "Popularity 0.0584 / 0.0282",
], size=14)
text(s, 0.7, 5.6, 11.9, 1.1,
     "Honest finding: validation-selected BERT4Rec (0.0545 NDCG) is slightly below the default run's best checkpoint (0.0555) — both are reported.",
     15, False, NAVY)

# 10 — Beyond accuracy
s = add_slide(); title(s, "9. Results — beyond accuracy", "Accuracy and popularity bias are different axes")
image(s, TMP / "bey.png", 0.6, 1.35, 8.6, 3.9)
rect(s, 9.4, 1.4, 3.3, 4.6, RGBColor(0xFD, 0xF3, 0xEA))
text(s, 9.65, 1.7, 2.9, 0.4, "Key contrast", 16, True, ORANGE)
bullets(s, 9.65, 2.25, 2.85, 3.3, [
    "SASRec: Cov 0.481, AvgPop 136",
    "BERT4Rec: Cov 0.383, AvgPop 151",
    "LightGCN: Cov 0.077, AvgPop 292",
    "Popularity: Cov 0.044, AvgPop 312",
], size=14)
text(s, 0.7, 5.6, 11.9, 1.1,
     "LightGCN has ALS-level accuracy but the worst coverage: it concentrates on head items. Debiasing is most useful here.",
     15, False, NAVY)

# 11 — CDR method
s = add_slide(); title(s, "10. Novel contribution — CDR", "Calibrated Debiasing Re-ranking")
rect(s, 0.7, 1.4, 11.9, 1.3, LIGHT)
text(s, 1.0, 1.7, 11.3, 0.8, "s′ᵤᵢ = sᵤᵢ · ( p_ref / pᵢ )^λ     pᵢ = train frequency,  p_ref = 1/|I|",
     24, True, NAVY, PP_ALIGN.CENTER)
bullets(s, 0.8, 3.0, 5.7, 3.6, [
    "Post-hoc: no retraining, model-agnostic (applied to cached full-sort scores).",
    "λ = 0 recovers the base model; larger λ demotes popular items more.",
    "Do-no-harm rule: largest λ with ≤1% NDCG loss — selected on VALIDATION.",
    "Selected λ applied to TEST exactly once.",
], size=16)
rect(s, 6.8, 3.0, 5.8, 3.5, RGBColor(0xFD, 0xF3, 0xEA))
text(s, 7.1, 3.3, 5.2, 0.4, "Ablations", 17, True, ORANGE)
bullets(s, 7.1, 3.85, 5.2, 2.4, [
    "cdr: multiplicative inverse propensity (ours)",
    "addpen: s − λ·log(p)",
    "expo: s / p^λ (exposure-style)",
    "Pareto frontier over λ + bootstrap p-values",
], size=15)

# 12 — Debiasing results
s = add_slide(); title(s, "11. Results — debiasing & Pareto frontier", "λ selected on validation; test evaluated once")
image(s, TMP / "pareto.png", 0.6, 1.35, 7.8, 3.9)
table(s, 8.6, 1.5, 4.1,
      ["Model / op", "λ", "ΔCov", "p"],
      [["SASRec expo", "0.05", "+0.0472", "<0.001"],
       ["LightGCN cdr", "0.3", "+0.0270", "<0.001"],
       ["BERT4Rec cdr", "0", "0", "1.0"],
       ["BERT4Rec addpen", "0.02", "+0.0072", "<0.001"]],
      col_widths=[1.9, 0.6, 0.9, 0.7], fs=11)
text(s, 0.7, 5.6, 11.9, 1.1,
     "All coverage gains are statistically significant with NO significant NDCG loss — a genuine accuracy/bias trade-off.",
     15, True, NAVY)

# 13 — Significance
s = add_slide(); title(s, "12. Seed variance & significance", "Are the differences real?")
image(s, TMP / "seeds.png", 0.6, 1.35, 6.0, 3.3)
table(s, 6.9, 1.5, 5.7,
      ["Comparison", "ΔNDCG", "p", "ΔHR", "p", "Sig?"],
      [["SASRec vs BERT4Rec", "+0.0022", "0.594", "+0.0177", "0.032", "yes"],
       ["SASRec vs LightGCN", "+0.0088", "0.169", "+0.0315", "0.0066", "yes"],
       ["BERT4Rec vs LightGCN", "+0.0066", "0.302", "+0.0138", "0.226", "no"]],
      col_widths=[2.2, 0.9, 0.7, 0.9, 0.7, 0.5], fs=10)
bullets(s, 0.7, 5.0, 11.9, 1.7, [
    "3-seed means: SASRec 0.0579 ± 0.0009, BERT4Rec 0.0557 ± 0.0008, LightGCN 0.0491 ± 0.0029.",
    "Paired bootstrap over 942 users (10,000 resamples) — HR differences are significant, NDCG differences are not.",
], size=15)

# 14 — Reproducibility
s = add_slide(); title(s, "13. Reproducibility & artifacts", "Everything needed to reproduce the study")
rect(s, 0.7, 1.4, 5.7, 4.9, LIGHT)
text(s, 1.0, 1.7, 5.1, 0.4, "Deliverables", 17, True, NAVY)
bullets(s, 1.0, 2.3, 5.0, 3.5, [
    "recsys_deep_eval_report.md/.html (11 tables)",
    "recsys_all_results.md (all numbers)",
    "3 SVG figures + workflow diagram",
    "14 pipeline scripts + requirements.txt",
    "SUBMISSION_PACKAGE/ (clean copy)",
], size=15)
rect(s, 6.7, 1.4, 5.9, 4.9, RGBColor(0xEE, 0xF7, 0xF0))
text(s, 7.0, 1.7, 5.3, 0.4, "Environment & sharing", 17, True, GREEN)
bullets(s, 7.0, 2.3, 5.3, 3.5, [
    "5 RecBole site-packages patches + torch.load shim",
    "GPU venv (CUDA 12.1) and CPU base env",
    "Private GitHub repo: movielens-recsys-study",
    "Anonymised fork for reviewers after acceptance",
], size=15)

# 15 — Conclusion
s = add_slide(); title(s, "14. Conclusion, limitations & next steps", "From project to conference submission")
bullets(s, 0.7, 1.4, 6.0, 5.3, [
    "Best model: SASRec on both accuracy and beyond-accuracy (HR 0.132, NDCG 0.058, Cov 0.48).",
    "CDR/expo gives significant coverage gains at no significant NDCG loss.",
    "Seed variance is comparable to hyperparameter effects — single-seed claims are fragile.",
    "Limitations: small/old datasets, 3 seeds, coarse grids, post-hoc debiasing, single split.",
    "Honest framing: rigorous empirical study, NOT a new algorithm claim.",
], size=16)
rect(s, 7.0, 1.4, 5.6, 4.9, RGBColor(0xFD, 0xF3, 0xEA))
text(s, 7.3, 1.7, 5.0, 0.4, "Roadmap to ICDM 2027 (deadline 6 Jun)", 16, True, ORANGE)
bullets(s, 7.3, 2.3, 5.0, 3.6, [
    "Stronger debiasing baselines (learned re-ranker, fairness).",
    "IEEE 2-column 10-page formatting, BibTeX, anonymisation.",
    "Final number cross-check and camera-ready PDF.",
    "Target workshop first if main-track risk is too high.",
], size=15)

out = BASE / "Project_Presentation.pptx"
prs.save(out)
print(f"Presentation saved: {out} ({out.stat().st_size/1024:.0f} KB, {len(prs.slides.__iter__.__self__._sldIdLst)} slides)")
