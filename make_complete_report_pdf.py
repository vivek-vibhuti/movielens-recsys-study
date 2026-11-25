"""
Generate a complete descriptive PDF: exact project title, everything done so
far, and ALL result tables (read directly from recsys_all_results.md).
"""
import pathlib
import re

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak, KeepTogether)

BASE = pathlib.Path(__file__).resolve().parent
OUT = BASE / "Comparative_Analysis_Movie_Recommendation_Complete_Report.pdf"
TMP = BASE / "_ppt_tmp"

TITLE = "Comparative Analysis of Machine Learning Techniques for Personalized Movie Recommendation"
SUBTITLE = "Complete descriptive report of work completed so far"

NAVY = colors.HexColor("#0B3D66")
BLUE = colors.HexColor("#0B5CAD")
ORANGE = colors.HexColor("#E07B39")
GREEN = colors.HexColor("#2E8B57")
LIGHT = colors.HexColor("#EAF1F9")
GREY = colors.HexColor("#555555")

REPL = {"λ": "lambda", "±": "+/-", "≤": "<=", "≥": ">=", "↔": "vs",
        "Δ": "diff", "—": "-", "→": "->", "·": "-", "²": "2"}


def clean(s):
    s = s.replace("**", "")
    for k, v in REPL.items():
        s = s.replace(k, v)
    return s.strip()


def parse_tables(path):
    text = path.read_text(encoding="utf-8")
    tables, cur = [], None
    for line in text.splitlines():
        if line.startswith("## Table"):
            cur = {"title": clean(line[3:].strip()), "headers": None, "rows": []}
            tables.append(cur)
        elif cur is not None and line.startswith("|"):
            parts = [clean(p) for p in line.strip().strip("|").split("|")]
            if all(set(p) <= set("-: ") for p in parts):
                continue
            if cur["headers"] is None:
                cur["headers"] = parts
            else:
                cur["rows"].append(parts)
    return tables


tables = parse_tables(BASE / "recsys_all_results.md")

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=16, textColor=NAVY,
                    spaceBefore=6, spaceAfter=10)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, textColor=BLUE,
                    spaceBefore=8, spaceAfter=5)
BODY = ParagraphStyle("BODY", parent=styles["BodyText"], fontSize=10, leading=14,
                      textColor=colors.HexColor("#222222"), spaceAfter=6)
NOTE = ParagraphStyle("NOTE", parent=BODY, fontSize=9.5, textColor=colors.HexColor("#8B4513"),
                      leftIndent=8, rightIndent=8)
COVER_TITLE = ParagraphStyle("CT", parent=styles["Title"], fontSize=24, leading=30,
                             textColor=NAVY, spaceAfter=18)
COVER_SUB = ParagraphStyle("CS", parent=BODY, fontSize=13, textColor=ORANGE, spaceAfter=10)

story = []

def p(t, style=BODY):
    story.append(Paragraph(clean(t), style))

def bullets(items, style=BODY):
    for it in items:
        story.append(Paragraph("&bull; " + clean(it), style))
    story.append(Spacer(1, 4))

def mk_table(headers, rows, widths=None, fs=8.5, repeat=1):
    data = [[Paragraph(clean(h), ParagraphStyle("th", fontName="Helvetica-Bold",
                                                fontSize=fs, textColor=colors.white))
             for h in headers]]
    for r in rows:
        data.append([Paragraph(clean(str(c)), ParagraphStyle("td", fontName="Helvetica",
                                                              fontSize=fs, leading=fs + 2))
                     for c in r])
    n = len(headers)
    avail = A4[0] - 36 * mm
    if widths is None:
        widths = [avail / n] * n
    t = Table(data, colWidths=widths, repeatRows=repeat)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B8C8D8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return t

def add_table_block(tbl):
    story.append(Paragraph(tbl["title"], H2))
    if not tbl["headers"]:
        return
    fs = 7.2 if len(tbl["headers"]) >= 9 else (8.0 if len(tbl["headers"]) >= 6 else 8.8)
    story.append(mk_table(tbl["headers"], tbl["rows"], fs=fs))
    story.append(Spacer(1, 8))

def add_fig(name, caption):
    path = TMP / name
    if path.exists():
        story.append(Image(str(path), width=150 * mm, height=63 * mm))
        p(caption, NOTE)
        story.append(Spacer(1, 6))


# --------------------------------------------------------------------------- #
# Cover
# --------------------------------------------------------------------------- #
story.append(Spacer(1, 30 * mm))
p(TITLE, COVER_TITLE)
p(SUBTITLE, COVER_SUB)
story.append(Spacer(1, 6 * mm))
story.append(mk_table(["Item", "Detail"], [
    ["Student", "Vivek Vibhuti"],
    ["Course / guide", "Project report for ma'am"],
    ["Datasets", "MovieLens 100K and MovieLens 1M"],
    ["Status", "ML-100K study complete; ICDM 2027 preparation in progress"],
    ["Repository", "github.com/vivek-vibhuti/movielens-recsys-study (private)"],
], widths=[45 * mm, 125 * mm], fs=9.5))
story.append(Spacer(1, 10 * mm))
p("This report explains, in simple and detailed language, what has been done so far. "
  "Every number shown comes from an actual experiment; nothing is guessed or estimated.", NOTE)
story.append(PageBreak())

# --------------------------------------------------------------------------- #
# Work done
# --------------------------------------------------------------------------- #
p("1. What I have done so far", H1)
p("The project is complete for the ML-100K dataset and is now being strengthened for a conference submission. "
  "The checklist below is taken from the project log.")
bullets([
    "Fixed one frozen evaluation protocol and implemented it twice (from scratch and in RecBole).",
    "Implemented all five required algorithms: Popularity, User-KNN, Item-KNN, SVD and Hybrid, plus ALS.",
    "Added three deep baselines: SASRec, BERT4Rec and LightGCN, using RecBole 1.2.1.",
    "Ran a full 4-point validation-only hyperparameter grid for each deep model; the test split was evaluated once.",
    "Repeated all deep models with seeds 2026, 2027 and 2028 and reported mean +/- standard deviation.",
    "Ran paired-bootstrap significance tests (10,000 resamples) between the deep models.",
    "Measured beyond-accuracy metrics: catalogue coverage, average popularity and tail percentage.",
    "Added a second rating-prediction track with MAE and RMSE for the five required algorithms.",
    "Added Precision@10 to the classical baselines and repeated them over three seeds.",
    "Implemented the novel CDR debiasing re-ranker with two ablations, a lambda sweep and a Pareto frontier.",
    "Fixed the lambda selection so it uses validation only; test is evaluated once at the chosen lambda.",
    "Ran secondary ML-1M deep experiments and reported them honestly as reduced-budget results.",
    "Created 11 unified tables, 3 charts, a full report, a 15-slide presentation, a 15-page explanation and a title/abstract PDF.",
    "Created a clean SUBMISSION_PACKAGE folder and pushed everything to a private GitHub repository.",
])
p("Status at a glance", H2)
story.append(mk_table(["Area", "Status", "Evidence"], [
    ["ML-100K experiments", "COMPLETE", "Tables 1-10, charts, 3 seeds"],
    ["ML-1M deep results", "COMPLETE (reduced budget)", "Table 11"],
    ["Debiasing + significance", "COMPLETE", "Tables 7-8, bootstrap"],
    ["ICDM 2027 formatting", "PENDING (planned May 2027)", "ICDM2027_submission.md"],
], widths=[45 * mm, 50 * mm, 75 * mm], fs=8.5))
story.append(PageBreak())

# --------------------------------------------------------------------------- #
# Aim, protocol, data, algorithms, metrics, setup
# --------------------------------------------------------------------------- #
p("2. Aim and research questions", H1)
p("The aim was to compare machine-learning techniques for personalised movie recommendation in a fair, "
  "reproducible way, and to study popularity bias beyond accuracy.")
bullets([
    "Q1: Which model predicts a user's next movie best when all models use exactly the same split?",
    "Q2: Do the most accurate models also recommend a healthy mix of popular and niche films?",
    "Q3: Can a post-hoc re-ranker improve coverage without hurting accuracy?",
    "Q4: How much do the conclusions depend on the random seed?",
])

p("3. Frozen evaluation protocol", H1)
p("For every user, interactions are sorted by time. The most recent item is test, the second-most-recent is "
  "validation, and the rest is training. Ties are broken by item id. At evaluation time all items are ranked "
  "and seen items are masked; only the top 10 are considered. Hyperparameters and the debiasing strength are "
  "chosen on validation only, and the test split is evaluated once per model.")
story.append(mk_table(["Rule", "Setting", "Why"], [
    ["Feedback", "implicit, rating >= 4", "standard MovieLens implicit protocol"],
    ["Split", "per-user temporal leave-one-out", "predict the NEXT item"],
    ["Train/Val/Test", "all but last 2 / 2nd-last / last", "no future leakage"],
    ["Ranking", "full sort, seen items masked, k=10", "no shortcut"],
    ["Tuning", "validation only", "unbiased comparison"],
    ["Test", "evaluated once", "no test-set selection"],
], widths=[38 * mm, 62 * mm, 70 * mm], fs=8.5))

p("4. Datasets and preprocessing", H1)
story.append(mk_table(["Dataset", "Raw ratings", "Rating >= 4", "Users", "Items"], [
    ["ML-100K", "100,000", "55,375", "942", "1,447"],
    ["ML-1M", "1,000,209", "575,281", "6,038", "3,700"],
], widths=[35 * mm, 35 * mm, 35 * mm, 30 * mm, 30 * mm], fs=8.5))
p("For the rating-prediction track all ratings 1-5 are kept; for the ranking track only ratings 4 and 5 are kept. "
  "Popularity counts are computed from the training split only.", NOTE)

p("5. Algorithms covered", H1)
story.append(mk_table(["Algorithm", "Family", "Description"], [
    ["Popularity", "baseline", "globally most-watched movies"],
    ["User-KNN", "neighbourhood", "similar users' liked movies"],
    ["Item-KNN", "neighbourhood", "movies similar to those liked"],
    ["SVD", "matrix factorisation", "PureSVD of the binary user-item matrix"],
    ["Hybrid", "combination", "z-scored Item-KNN + SVD blend"],
    ["ALS", "implicit MF", "confidence-weighted factorisation"],
    ["SASRec", "sequential deep", "unidirectional self-attention"],
    ["BERT4Rec", "sequential deep", "bidirectional masked-item Transformer"],
    ["LightGCN", "graph deep", "bipartite graph convolution"],
], widths=[35 * mm, 45 * mm, 90 * mm], fs=8.5))

p("6. Metrics", H1)
story.append(mk_table(["Metric", "Better", "Meaning"], [
    ["HR@10 / NDCG@10 / MRR@10", "higher", "was the next movie in the top 10, and where?"],
    ["Precision@10", "higher", "fraction of top 10 that is relevant"],
    ["Coverage@10", "higher", "fraction of catalogue ever recommended"],
    ["AveragePopularity@10", "lower", "how famous the recommended movies are"],
    ["TailPercentage@10", "higher", "share from the bottom 20% of items"],
    ["MAE / RMSE", "lower", "error in predicted star rating"],
], widths=[55 * mm, 25 * mm, 90 * mm], fs=8.5))

p("7. Experimental setup", H1)
story.append(mk_table(["Setting", "Value"], [
    ["Deep-model grid", "4 validation points per model (learning rate + regularisation/dropout)"],
    ["Seeds", "2026, 2027, 2028"],
    ["Bootstrap", "10,000 user resamples"],
    ["Hardware", "Intel i5-13500HX + RTX 4050 (6 GB)"],
    ["Software", "Python 3.11, RecBole 1.2.1, PyTorch 2.5.1+cu121 (GPU venv)"],
    ["Environment", "5 automated RecBole patches + torch.load shim"],
], widths=[45 * mm, 125 * mm], fs=8.5))
story.append(PageBreak())

# --------------------------------------------------------------------------- #
# All result tables
# --------------------------------------------------------------------------- #
p("8. Complete results - all tables", H1)
p("All tables below are generated directly from the result files. Special symbols are written in plain words "
  "(lambda, +/-, <=) so the PDF is readable everywhere.")

for i, tbl in enumerate(tables):
    add_table_block(tbl)
    if i == 1:  # after beyond-accuracy
        add_fig("acc.png", "Figure 1: Accuracy comparison (ML-100K).")
        add_fig("bey.png", "Figure 2: Catalogue coverage and average popularity.")
    if i == 2:  # after 3-seed table
        add_fig("seeds.png", "Figure 3: Three-seed mean +/- std for the deep models.")
    if i == 7:  # after validation lambda sweep
        add_fig("pareto.png", "Figure 4: Accuracy versus popularity-bias frontier.")

story.append(PageBreak())

# --------------------------------------------------------------------------- #
# Honest status, reproducibility, limitations
# --------------------------------------------------------------------------- #
p("9. Honest status: done and pending", H1)
story.append(mk_table(["Done", "Pending / optional"], [
    ["All ML-100K experiments and 11 tables", "IEEE 10-page camera-ready formatting (May 2027)"],
    ["Full grids, 3 seeds, significance tests", "Stronger debiasing baselines (learned re-ranker, fairness)"],
    ["CDR with validation-only lambda selection", "More recent / larger datasets"],
    ["Private GitHub repository + submission package", "Final page-limit and anonymity check"],
], widths=[85 * mm, 85 * mm], fs=8.5))

p("10. Reproducibility", H1)
bullets([
    "All scripts are in the project folder and in SUBMISSION_PACKAGE/code/.",
    "make_report.py regenerates every table, chart and the injected report.",
    "apply_recbole_patches.py applies all five RecBole compatibility patches automatically.",
    "requirements.txt and GPU_SETUP.md document the exact environment.",
    "The project is pushed to a private GitHub repository with a clean working tree.",
])

p("11. Limitations and future work", H1)
bullets([
    "The datasets are small and old; ML-1M deep runs used reduced budgets.",
    "Only three seeds were used, and there is one temporal split per dataset.",
    "CDR is post-hoc: it moves along the bias/accuracy frontier but cannot fix a weak base model.",
    "Future work: learned re-ranking baselines, head/tail user fairness, larger datasets, full ML-1M runs.",
])

p("12. Honest novelty note", H1)
p("CDR is a post-hoc inverse-propensity re-ranker in the lineage of Steck (2018) and Yang et al. (2018). "
  "The contribution of this project is the frozen protocol, validation-only selection, do-no-harm rule, "
  "Pareto frontier, significance testing, and full reproducibility - not the invention of a fundamentally "
  "new algorithm. This is how the work should be presented to the guide and to reviewers.", NOTE)

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#B8C8D8"))
    canvas.line(18 * mm, 14 * mm, A4[0] - 18 * mm, 14 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GREY)
    canvas.drawString(18 * mm, 9 * mm, "Comparative Analysis of ML Techniques for Personalized Movie Recommendation")
    canvas.drawRightString(A4[0] - 18 * mm, 9 * mm, "Page %d" % doc.page)
    canvas.restoreState()

doc = SimpleDocTemplate(str(OUT), pagesize=A4,
                        leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=16 * mm, bottomMargin=18 * mm,
                        title=TITLE, author="Vivek Vibhuti")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Saved: {OUT} ({OUT.stat().st_size/1024:.0f} KB)")
