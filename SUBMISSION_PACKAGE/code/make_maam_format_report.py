"""
Complete project report in ma'am's requested format:
architecture, explicit objectives, literature-gap, working UI, cold-start,
diversity/ILD, genre analysis, efficiency, final comparison + ALL tables.
"""
import pathlib
import re

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak)

BASE = pathlib.Path(__file__).resolve().parent
TMP = BASE / "_ppt_tmp"
OUT = BASE / "Project_Report_Maam_Format.pdf"

TITLE = "Comparative Analysis of Machine Learning Techniques for Personalized Movie Recommendation"
NAVY = colors.HexColor("#0B3D66")
BLUE = colors.HexColor("#0B5CAD")
ORANGE = colors.HexColor("#E07B39")
GREEN = colors.HexColor("#2E8B57")
LIGHT = colors.HexColor("#EAF1F9")
GREY = colors.HexColor("#555555")

REPL = {"λ": "lambda", "±": "+/-", "≤": "<=", "≥": ">=", "↔": "vs",
        "Δ": "diff", "—": "-", "→": "->", "·": "-", "²": "2"}


def clean(s):
    s = str(s).replace("**", "")
    for k, v in REPL.items():
        s = s.replace(k, v)
    return s.strip()


def parse_tables(path):
    text = path.read_text(encoding="utf-8")
    out, cur = [], None
    for line in text.splitlines():
        if line.startswith("## Table"):
            cur = {"title": clean(line[3:].strip()), "headers": None, "rows": []}
            out.append(cur)
        elif cur is not None and line.startswith("|"):
            parts = [clean(p) for p in line.strip().strip("|").split("|")]
            if all(set(p) <= set("-: ") for p in parts):
                continue
            if cur["headers"] is None:
                cur["headers"] = parts
            else:
                cur["rows"].append(parts)
    return out


result_tables = parse_tables(BASE / "recsys_all_results.md")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, textColor=NAVY, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=11.5, textColor=BLUE, spaceBefore=8, spaceAfter=5)
BODY = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9.7, leading=13, spaceAfter=5)
NOTE = ParagraphStyle("N", parent=BODY, fontSize=9, textColor=colors.HexColor("#8B4513"))
CT = ParagraphStyle("CT", parent=ss["Title"], fontSize=22, leading=28, textColor=NAVY)

story = []

def p(t, st=BODY):
    story.append(Paragraph(clean(t), st))

def bullets(items, st=BODY):
    for it in items:
        story.append(Paragraph("&bull; " + clean(it), st))
    story.append(Spacer(1, 3))

def mk(headers, rows, widths=None, fs=8.2):
    data = [[Paragraph(clean(h), ParagraphStyle("th", fontSize=fs, fontName="Helvetica-Bold",
                                               textColor=colors.white)) for h in headers]]
    for r in rows:
        data.append([Paragraph(clean(c), ParagraphStyle("td", fontSize=fs, leading=fs+2)) for c in r])
    n = len(headers); avail = A4[0] - 36*mm
    if widths is None:
        widths = [avail/n]*n
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), NAVY),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, LIGHT]),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#B8C8D8")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 3), ("RIGHTPADDING", (0,0), (-1,-1), 3),
        ("TOPPADDING", (0,0), (-1,-1), 2.5), ("BOTTOMPADDING", (0,0), (-1,-1), 2.5),
    ]))
    return t

def add_result(tbl):
    story.append(Paragraph(tbl["title"], H2))
    if tbl["headers"]:
        fs = 7.0 if len(tbl["headers"]) >= 9 else (7.8 if len(tbl["headers"]) >= 6 else 8.5)
        story.append(mk(tbl["headers"], tbl["rows"], fs=fs))
    story.append(Spacer(1, 7))

def fig(name, caption, w=150*mm, h=63*mm):
    path = TMP / name
    if path.exists():
        story.append(Image(str(path), width=w, height=h))
        p(caption, NOTE)
        story.append(Spacer(1, 5))


# ---- Cover ----
story.append(Spacer(1, 25*mm))
p(TITLE, CT)
p("Complete project report prepared for ma'am", ParagraphStyle("s", parent=BODY, fontSize=12, textColor=ORANGE))
story.append(Spacer(1, 5*mm))
story.append(mk(["Item", "Detail"], [
    ["Student", "Vivek Vibhuti"],
    ["Datasets", "MovieLens 100K and 1M"],
    ["Status", "ML-100K study complete; conference formatting pending"],
    ["Repository", "github.com/vivek-vibhuti/movielens-recsys-study (private)"],
], widths=[40*mm, 130*mm], fs=9))
p("This report follows ma'am's format: architecture, explicit objectives, literature review and research gap, "
  "working recommendation UI, cold-start discussion, diversity analysis, genre analysis, computational efficiency, "
  "final comparison, and all experimental tables.", NOTE)
story.append(PageBreak())

# ---- Objectives ----
p("1. Explicit objectives", H1)
p("The objectives of this project are:")
bullets([
    "To implement classical and deep-learning-based movie recommendation algorithms.",
    "To compare their recommendation performance using a common temporal evaluation protocol.",
    "To evaluate recommendation quality using both accuracy and beyond-accuracy metrics.",
    "To investigate popularity bias and catalogue coverage in movie recommendations.",
    "To study whether post-hoc debiasing can improve recommendation diversity without significantly reducing accuracy.",
])

# ---- Architecture ----
p("2. System architecture diagram", H1)
fig("architecture.png", "Figure 1: System architecture — from raw MovieLens data to final debiased recommendations.", 150*mm, 180*mm)
story.append(PageBreak())

# ---- Methodology ----
p("3. Methodology flowchart", H1)
fig("methodology.png", "Figure 2: Methodology — preprocessing, split, validation-only tuning, test-once evaluation and debiasing.", 170*mm, 70*mm)

# ---- Literature ----
p("4. Literature review and research gap", H1)
lit = (BASE / "literature_review.md").read_text(encoding="utf-8").splitlines()
hdr = [c.strip() for c in lit[0].strip("|").split("|")]
rows = [[c.strip() for c in l.strip("|").split("|")] for l in lit[2:] if l.startswith("|")]
story.append(mk(hdr, rows, fs=7.0))
story.append(Spacer(1, 5))
p("Research gap", H2)
bullets([
    "Existing studies often focus mainly on accuracy.",
    "They use different train/test protocols, making comparisons unfair.",
    "Most report single-seed results.",
    "They provide limited analysis of popularity bias and catalogue coverage.",
    "Statistical significance is rarely tested.",
    "Reproducibility is often incomplete.",
])
p("Our contribution", H2)
bullets([
    "One frozen temporal evaluation protocol across all nine models.",
    "Validation-only hyperparameter selection with three random seeds.",
    "Beyond-accuracy evaluation plus paired bootstrap significance testing.",
    "Popularity-bias re-ranking with a do-no-harm lambda rule and Pareto analysis.",
    "Fully reproducible implementation, private repository and clean submission package.",
])
story.append(PageBreak())

# ---- UI ----
p("5. Working recommendation interface", H1)
p("A small Streamlit application (recommendation_app.py) converts the project into a demonstrable software system. "
  "Run it with: <b>streamlit run recommendation_app.py</b>")
bullets([
    "Select a test user and a model (SASRec, BERT4Rec or LightGCN).",
    "See the top-10 recommended movies with real MovieLens titles.",
    "See that model's measured HR@10, NDCG@10, coverage and average popularity.",
    "The held-out item for the selected user is shown for verification.",
])
story.append(mk(["UI element", "What it shows"], [
    ["User selector", "one of the 942 test users"],
    ["Model selector", "SASRec / BERT4Rec / LightGCN"],
    ["Recommended movies", "top-10 titles from cached full-sort scores"],
    ["Performance cards", "HR, NDCG, coverage, average popularity"],
], widths=[50*mm, 120*mm], fs=8.5))
p("The app was import-tested successfully with Streamlit 1.67.", NOTE)

# ---- Cold start ----
p("6. Cold-start discussion", H1)
p("Cold-start users", H2)
bullets([
    "A new user has little or no interaction history.",
    "Sequential models (SASRec, BERT4Rec) cannot exploit much history.",
    "Item-KNN and SVD also have weak personalisation signals; popularity is the safe fallback.",
])
p("Cold-start movies", H2)
bullets([
    "A new movie has few or no interactions.",
    "Collaborative filtering struggles because the item has no embedding or similarity history.",
    "Content-based metadata (genres) would help, but this study is collaborative-only.",
])
p("The current MovieLens setup does not fully solve cold start; it is an important limitation and an excellent viva question: "
  "'What happens when a new user joins the platform?'", NOTE)
story.append(PageBreak())

# ---- Diversity + genre + efficiency ----
p("7. Diversity and genre analysis", H1)
ild = (BASE / "ild_results.md").read_text(encoding="utf-8").splitlines()
gen = (BASE / "genre_results.md").read_text(encoding="utf-8").splitlines()
story.append(mk([c.strip() for c in ild[0].strip("|").split("|")],
                [[c.strip() for c in l.strip("|").split("|")] for l in ild[2:] if l.startswith("|")],
                widths=[80*mm, 90*mm], fs=8.5))
p("Intra-List Diversity (ILD) measures how different the genres inside one top-10 list are (higher is better). "
  "LightGCN and SVD produce slightly more genre-diverse lists; SASRec is the most concentrated.", NOTE)
fig("genres.png", "Figure 3: Genre distribution of the top-10 recommendations.", 160*mm, 67*mm)
story.append(mk([c.strip() for c in gen[0].strip("|").split("|")],
                [[c.strip() for c in l.strip("|").split("|")] for l in gen[2:] if l.startswith("|")],
                fs=7.5))

p("8. Computational efficiency", H1)
story.append(mk(["Model", "Training time (ML-100K)", "Comment"], [
    ["Popularity", "0.00 s", "counting only"],
    ["Item-KNN", "0.25 s", "similarity matrix"],
    ["User-KNN", "0.16 s", "similarity matrix"],
    ["SVD (rank 32)", "0.15 s", "truncated SVD"],
    ["Hybrid", "0.31 s", "KNN + SVD"],
    ["ALS", "2.81 s", "12 alternating iterations"],
    ["LightGCN (full grid)", "97 s", "GPU, 20 epochs"],
    ["SASRec (full grid)", "559 s", "GPU, 22 epochs"],
    ["BERT4Rec (full grid)", "556 s", "GPU, 30 epochs"],
], widths=[45*mm, 50*mm, 75*mm], fs=8.2))
p("The deep models cost roughly 100-600x more training time than classical baselines. "
  "SASRec's accuracy and coverage advantage must be weighed against this cost.", NOTE)
story.append(PageBreak())

# ---- All result tables ----
p("9. Complete experimental results (all tables)", H1)
p("All tables below are generated directly from the result files; symbols are written in plain words.")
for i, tbl in enumerate(result_tables):
    add_result(tbl)
    if i == 1:
        fig("acc.png", "Figure 4: Accuracy comparison.", 145*mm, 61*mm)
        fig("bey.png", "Figure 5: Coverage and average popularity.", 145*mm, 61*mm)
    if i == 2:
        fig("seeds.png", "Figure 6: Three-seed mean +/- std.", 140*mm, 60*mm)
    if i == 7:
        fig("pareto.png", "Figure 7: Accuracy versus popularity-bias frontier.", 140*mm, 60*mm)

story.append(PageBreak())

# ---- Final comparison + conclusion ----
p("10. Final comparison table", H1)
story.append(mk(["Model", "HR@10", "NDCG@10", "Prec@10", "Coverage", "AvgPop", "Train time"], [
    ["SASRec", "0.1316", "0.0579", "0.0132", "0.4814", "135.64", "559 s"],
    ["BERT4Rec", "0.1139", "0.0557", "0.0114", "0.3833", "151.00", "556 s"],
    ["LightGCN", "0.1001", "0.0491", "0.0100", "0.0767", "291.65", "97 s"],
    ["ALS", "0.0888", "0.0438", "0.0089", "0.4131", "148.00", "2.81 s"],
    ["User-KNN", "0.0945", "0.0427", "0.0094", "0.2122", "211.54", "0.16 s"],
    ["SVD", "0.0892", "0.0404", "0.0089", "0.2764", "174.40", "0.15 s"],
    ["Hybrid", "0.0892", "0.0410", "0.0089", "0.2232", "188.24", "0.31 s"],
    ["Item-KNN", "0.0743", "0.0359", "0.0074", "0.0968", "262.72", "0.25 s"],
    ["Popularity", "0.0584", "0.0282", "0.0058", "0.0442", "311.99", "0.00 s"],
], fs=7.6))
p("SASRec is the best overall model. LightGCN is much cheaper but has the worst catalogue coverage. "
  "This table answers the practical question: is the accuracy gain worth the extra cost?", NOTE)

p("11. Conclusion", H1)
bullets([
    "The project is complete for ML-100K and uses one fair, frozen protocol across all nine models.",
    "SASRec wins on accuracy and beyond-accuracy; popularity bias is a separate axis.",
    "CDR and its exposure ablation significantly improve coverage with no significant NDCG loss.",
    "All requested additions are present: architecture, objectives, literature gap, UI, cold start, diversity, genre and efficiency.",
    "Remaining work is presentation-only: IEEE formatting and a final cross-check before ICDM 2027.",
])

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#B8C8D8"))
    canvas.line(18*mm, 14*mm, A4[0]-18*mm, 14*mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(GREY)
    canvas.drawString(18*mm, 9*mm, "Comparative Analysis of ML Techniques for Personalized Movie Recommendation")
    canvas.drawRightString(A4[0]-18*mm, 9*mm, "Page %d" % doc.page)
    canvas.restoreState()

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                        topMargin=15*mm, bottomMargin=17*mm, title=TITLE,
                        author="Vivek Vibhuti")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Saved: {OUT} ({OUT.stat().st_size/1024:.0f} KB)")
