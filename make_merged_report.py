"""
Merge the unique content of:
  Comparative_Analysis_Movie_Recommendation_Complete_Report.pdf
  Project_Explanation_15_Pages.pdf
into one comprehensive PDF + DOCX with no duplicated sections.
"""
import pathlib
import re

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, PageBreak)

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = pathlib.Path(__file__).resolve().parent
TMP = BASE / "_ppt_tmp"
PDF_OUT = BASE / "Merged_Project_Report.pdf"
DOCX_OUT = BASE / "Merged_Project_Report.docx"

TITLE = "Comparative Analysis of Machine Learning Techniques for Personalized Movie Recommendation"
NAVY = colors.HexColor("#0B3D66")
BLUE = colors.HexColor("#0B5CAD")
ORANGE = colors.HexColor("#E07B39")
LIGHT = colors.HexColor("#EAF1F9")

REPL = {"λ": "lambda", "±": "+/-", "≤": "<=", "≥": ">=", "↔": "vs",
        "Δ": "d", "—": "-", "→": "->", "·": "-", "²": "2"}
def clean(s):
    s = str(s).replace("**", "")
    for k, v in REPL.items():
        s = s.replace(k, v)
    return s.strip()


def parse_md_tables(path):
    out, cur = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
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


result_tables = parse_md_tables(BASE / "recsys_all_results.md")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, textColor=NAVY, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=11.5, textColor=BLUE, spaceBefore=8, spaceAfter=5)
BODY = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=13.5, spaceAfter=5)
NOTE = ParagraphStyle("N", parent=BODY, fontSize=9.5, textColor=colors.HexColor("#8B4513"))
CT = ParagraphStyle("CT", parent=ss["Title"], fontSize=22, leading=28, textColor=NAVY)

story = []

def p(t, st=BODY):
    story.append(Paragraph(clean(t), st))

def bl(items, st=BODY):
    for it in items:
        story.append(Paragraph("&bull; " + clean(it), st))
    story.append(Spacer(1, 3))

def mk(headers, rows, fs=8.2):
    data = [[Paragraph(clean(h), ParagraphStyle("th", fontSize=fs, fontName="Helvetica-Bold",
                                                textColor=colors.white)) for h in headers]]
    for r in rows:
        data.append([Paragraph(clean(c), ParagraphStyle("td", fontSize=fs, leading=fs+2)) for c in r])
    t = Table(data, colWidths=[(A4[0]-36*mm)/len(headers)]*len(headers), repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), NAVY),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, LIGHT]),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#B8C8D8")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 3), ("RIGHTPADDING", (0,0), (-1,-1), 3),
        ("TOPPADDING", (0,0), (-1,-1), 2.5), ("BOTTOMPADDING", (0,0), (-1,-1), 2.5),
    ]))
    return t

def fig(name, caption, width=150):
    path = TMP / name
    if path.exists():
        story.append(Image(str(path), width=width*mm, height=width*mm*0.42))
        p(caption, NOTE)

# ---------------- Cover ----------------
story.append(Spacer(1, 25*mm))
p(TITLE, CT)
p("Merged comprehensive report — unique content from the complete report and the 15-page explanation",
  ParagraphStyle("s", parent=BODY, fontSize=12, textColor=ORANGE))
story.append(Spacer(1, 5*mm))
story.append(mk(["Item", "Detail"], [
    ["Student", "Vivek Vibhuti"],
    ["Datasets", "MovieLens 100K and 1M"],
    ["Status", "ML-100K study complete; ICDM 2027 preparation in progress"],
    ["Repository", "github.com/vivek-vibhuti/movielens-recsys-study (private)"],
], fs=9))
p("Every number in this document comes from an actual experiment. Nothing is guessed or estimated.", NOTE)
story.append(PageBreak())

# ---------------- What done ----------------
p("1. What I have done so far", H1)
p("The ML-100K study is complete and is being strengthened for a conference submission.")
bl([
 "Fixed one frozen evaluation protocol and implemented it twice (from scratch and in RecBole).",
 "Implemented all five required algorithms: Popularity, User-KNN, Item-KNN, SVD and Hybrid, plus ALS.",
 "Added three deep baselines: SASRec, BERT4Rec and LightGCN using RecBole 1.2.1.",
 "Ran a full 4-point validation-only grid for each deep model; test evaluated once.",
 "Repeated all deep models with seeds 2026, 2027, 2028 and reported mean +/- std.",
 "Ran paired-bootstrap significance tests (10,000 resamples).",
 "Measured coverage, average popularity and tail percentage.",
 "Added a rating-prediction track with MAE and RMSE for the five required algorithms.",
 "Added Precision@10 and repeated classical baselines over three seeds.",
 "Implemented CDR with two ablations, a lambda sweep and a Pareto frontier.",
 "Fixed lambda selection to use validation only; test evaluated once at chosen lambda.",
 "Ran secondary ML-1M deep experiments and reported them honestly as reduced-budget.",
 "Created 11 unified tables, 3 charts, a full report, 15 slides, 15-page explanation, title/abstract PDF.",
 "Created a clean SUBMISSION_PACKAGE and pushed everything to a private GitHub repository.",
])
p("Status at a glance", H2)
story.append(mk(["Area", "Status", "Evidence"], [
    ["ML-100K experiments", "COMPLETE", "Tables 1-10, charts, 3 seeds"],
    ["ML-1M deep results", "COMPLETE (reduced budget)", "Table 11"],
    ["Debiasing + significance", "COMPLETE", "Tables 7-8, bootstrap"],
    ["ICDM 2027 formatting", "PENDING (May 2027)", "ICDM2027_submission.md"],
], fs=8.5))

# ---------------- Aim/objectives/questions ----------------
p("2. Aim, objectives and research questions", H1)
p("Aim: to compare machine-learning techniques for personalised movie recommendation fairly and reproducibly, and to study popularity bias beyond accuracy.")
p("Objectives", H2)
bl([
 "To implement classical and deep-learning-based movie recommendation algorithms.",
 "To compare their recommendation performance using a common temporal evaluation protocol.",
 "To evaluate recommendation quality using both accuracy and beyond-accuracy metrics.",
 "To investigate popularity bias and catalogue coverage in movie recommendations.",
 "To study whether post-hoc debiasing improves diversity without significantly reducing accuracy.",
])
p("Research questions", H2)
bl([
 "Q1: Which model predicts the next movie best under exactly the same split?",
 "Q2: Do accurate models also recommend a healthy mix of popular and niche films?",
 "Q3: Can post-hoc re-ranking improve coverage without hurting accuracy?",
 "Q4: How much do conclusions depend on the random seed?",
])

# ---------------- Problem + architecture ----------------
p("3. Problem and motivation", H1)
p("Online movie catalogues are too large to inspect (MovieLens-1M has one million ratings over 3,700 films). Recommender systems learn preferences and rank unseen items. Machine learning supplies models from neighbourhood methods and matrix factorisation to sequential attention and graph convolution. Accuracy alone is insufficient because popularity bias can concentrate recommendations on famous items.")
p("4. System architecture", H1)
fig("architecture.png", "Figure 1: System architecture from raw data to final debiased recommendations.", 120)
bl([
 "MovieLens Dataset -> Data Cleaning -> User-Movie Interaction Matrix -> Train/Valid/Test Split.",
 "Recommendation models: Popularity, User-KNN, Item-KNN, SVD, Hybrid, ALS, SASRec, BERT4Rec, LightGCN.",
 "Top-N Recommendation (k=10) -> Evaluation (HR, NDCG, MRR, Precision, Coverage, AvgPop, Tail%).",
 "Debiasing / CDR Re-ranking -> Final Recommendation.",
])

# ---------------- Methodology ----------------
p("5. Methodology flowchart and frozen protocol", H1)
fig("methodology.png", "Figure 2: Preprocessing, split, validation-only grid, test-once evaluation and debiasing.", 150)
story.append(mk(["Rule", "Setting", "Why"], [
    ["Feedback", "implicit, rating >= 4", "standard implicit protocol"],
    ["Split", "per-user temporal leave-one-out", "predict the NEXT item"],
    ["Train/Valid/Test", "all but last 2 / 2nd-last / last", "no future leakage"],
    ["Ranking", "full sort, seen items masked, k=10", "no shortcut"],
    ["Tuning / Test", "validation only / test once", "unbiased comparison"],
], fs=8.2))
p("CDR re-ranks full-sort scores by s' = s * (p_ref / p)^lambda. Lambda is chosen on validation by a do-no-harm rule (<=1% NDCG loss) and evaluated on test once. Ablations: addpen and expo.", NOTE)

# ---------------- Literature ----------------
p("6. Literature review and research gap", H1)
lit = (BASE / "literature_review.md").read_text(encoding="utf-8").splitlines()
hdr = [c.strip() for c in lit[0].strip("|").split("|")]
rows = [[c.strip() for c in l.strip("|").split("|")] for l in lit[2:] if l.startswith("|")]
story.append(mk(hdr, rows, fs=7.2))
p("Research gap", H2)
bl([
 "Existing studies focus mainly on accuracy and use different train/test protocols.",
 "Most report single-seed results with limited popularity-bias analysis.",
 "Statistical significance and reproducibility are often incomplete.",
])
p("Our contribution", H2)
bl([
 "One frozen temporal protocol for all nine models and validation-only tuning.",
 "Three seeds, paired bootstrap significance and beyond-accuracy metrics.",
 "Post-hoc CDR with a do-no-harm lambda rule, Pareto frontier, two ablations.",
 "Full reproducibility: scripts, patches, private repo and submission package.",
])
story.append(PageBreak())

# ---------------- Datasets, algorithms, metrics, setup ----------------
p("7. Datasets and algorithms", H1)
story.append(mk(["Dataset", "Raw ratings", "Rating >= 4", "Users", "Items"], [
    ["ML-100K", "100,000", "55,375", "942", "1,447"],
    ["ML-1M", "1,000,209", "575,281", "6,038", "3,700"],
], fs=8.2))
story.append(mk(["Algorithm", "Family", "Description"], [
    ["Popularity", "baseline", "globally most-watched movies"],
    ["User-KNN", "neighbourhood", "similar users' liked movies"],
    ["Item-KNN", "neighbourhood", "similar movies"],
    ["SVD", "MF", "PureSVD of binary matrix"],
    ["Hybrid", "combination", "z-scored ItemKNN + SVD"],
    ["ALS", "implicit MF", "confidence-weighted factorisation"],
    ["SASRec", "sequential", "unidirectional self-attention"],
    ["BERT4Rec", "sequential", "bidirectional masked-item Transformer"],
    ["LightGCN", "graph", "bipartite graph convolution"],
], fs=8.2))
p("8. Metrics and experimental setup", H1)
story.append(mk(["Metric", "Better", "Meaning"], [
    ["HR / NDCG / MRR / Precision", "higher", "next-item ranking quality"],
    ["Coverage / Tail%", "higher", "use of the long tail"],
    ["AvgPop", "lower", "less popularity bias"],
    ["MAE / RMSE", "lower", "predicted rating error"],
], fs=8.2))
story.append(mk(["Setting", "Value"], [
    ["Grid", "4 validation points per deep model"],
    ["Seeds", "2026 / 2027 / 2028"],
    ["Bootstrap", "10,000 user resamples"],
    ["Hardware", "i5-13500HX + RTX 4050 (6 GB)"],
    ["Software", "RecBole 1.2.1, PyTorch CUDA 12.1"],
], fs=8.2))

# ---------------- All result tables (unique, once each) ----------------
p("9. Complete experimental results (all 11 tables)", H1)
p("Tables below are pulled directly from the generated result files.")
for i, tbl in enumerate(result_tables):
    p(tbl["title"], H2)
    if tbl["headers"]:
        fs = 7.0 if len(tbl["headers"]) >= 9 else (7.8 if len(tbl["headers"]) >= 6 else 8.5)
        story.append(mk(tbl["headers"], tbl["rows"], fs=fs))
    if i == 1:
        fig("acc.png", "Figure 3: Accuracy comparison.", 140)
        fig("bey.png", "Figure 4: Coverage and average popularity.", 140)
    if i == 2:
        fig("seeds.png", "Figure 5: Three-seed mean +/- std.", 140)
    if i == 7:
        fig("pareto.png", "Figure 6: Accuracy versus bias frontier.", 140)
    story.append(Spacer(1, 6))

# ---------------- Extra unique analyses ----------------
p("10. Diversity, ILD and genre analysis", H1)
ild = (BASE / "ild_results.md").read_text(encoding="utf-8").splitlines()
gen = (BASE / "genre_results.md").read_text(encoding="utf-8").splitlines()
story.append(mk([c.strip() for c in ild[0].strip("|").split("|")],
                [[c.strip() for c in l.strip("|").split("|")] for l in ild[2:] if l.startswith("|")], fs=8.2))
fig("genres.png", "Figure 7: Genre distribution of top-10 recommendations.", 150)
story.append(mk([c.strip() for c in gen[0].strip("|").split("|")],
                [[c.strip() for c in l.strip("|").split("|")] for l in gen[2:] if l.startswith("|")], fs=7.5))

p("11. Working recommendation interface and cold start", H1)
p("recommendation_app.py is a working Streamlit app: streamlit run recommendation_app.py.")
bl([
 "Select a test user and a model (SASRec, BERT4Rec, SVD, Item-KNN).",
 "Recommended movies with real titles: Toy Story, Star Wars, Fargo, Silence of the Lambs, ...",
 "Performance cards: HR@10, NDCG@10, Coverage, Average popularity.",
 "Cold-start users: little history, sequential models weak, popularity fallback.",
 "Cold-start movies: no embedding/similarity history; content metadata would help.",
 "Viva answer: recommend by popularity until enough history is collected, then switch to personalised model.",
])

# ---------------- Honest status, reproducibility, limitations ----------------
p("12. Honest status: done and pending", H1)
story.append(mk(["Done", "Pending / optional"], [
    ["All ML-100K experiments, 11 tables, 3 seeds, significance", "IEEE 10-page camera-ready formatting"],
    ["CDR with validation-only lambda and Pareto", "Stronger debiasing baselines"],
    ["Private GitHub repo + SUBMISSION_PACKAGE", "Final number cross-check before submission"],
], fs=8.2))
p("13. Reproducibility", H1)
bl([
 "make_report.py regenerates all tables, charts and the injected report.",
 "apply_recbole_patches.py applies all five RecBole compatibility patches.",
 "requirements.txt and GPU_SETUP.md document the environment.",
 "Private GitHub repo: github.com/vivek-vibhuti/movielens-recsys-study.",
])
p("14. Limitations, future work and honest novelty note", H1)
bl([
 "Small, old datasets; three seeds; one temporal split; reduced-budget ML-1M runs.",
 "CDR is post-hoc: it moves along the bias/accuracy frontier but cannot fix a weak base model.",
 "Future: learned re-rankers, head/tail user fairness, larger datasets, full ML-1M runs.",
 "Novelty: CDR is in the Steck/Yang lineage. The contribution is the rigorous comparison and do-no-harm framing, not a new algorithm.",
])

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5); canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(18*mm, 10*mm, "Merged comprehensive project report")
    canvas.drawRightString(A4[0]-18*mm, 10*mm, "Page %d" % doc.page)
    canvas.restoreState()

doc = SimpleDocTemplate(str(PDF_OUT), pagesize=A4, leftMargin=18*mm, rightMargin=18*mm,
                        topMargin=16*mm, bottomMargin=17*mm, title=TITLE)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("PDF saved:", PDF_OUT)

# ---------------- DOCX version ----------------
d = Document()
s = d.sections[0]
s.top_margin = Inches(0.7); s.bottom_margin = Inches(0.7)
s.left_margin = Inches(0.8); s.right_margin = Inches(0.8)
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
d.add_heading(TITLE, 0)
d.add_paragraph("Merged comprehensive report — unique content from both source PDFs")

def add_para(t, bold=False, italic=False, size=10.5):
    p = d.add_paragraph(); r = p.add_run(clean(t)); r.bold = bold; r.italic = italic; r.font.size = Pt(size)

def add_bullets(items):
    for it in items: d.add_paragraph(clean(it), style="List Bullet")

def add_table(headers, rows):
    t = d.add_table(rows=1, cols=len(headers)); t.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = clean(h)
        for p in c.paragraphs:
            for r in p.runs: r.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row): cells[i].text = clean(str(v))

add_para("1. What I have done so far", True, size=14)
add_bullets([
 "Frozen protocol implemented twice; five required algorithms + ALS; three deep models.",
 "4-point validation grids, 3 seeds, paired bootstrap, beyond-accuracy metrics.",
 "Rating track with MAE/RMSE; Precision@10; CDR with two ablations and Pareto.",
 "Lambda chosen on validation; ML-1M deep secondary study; 11 tables and charts.",
 "SUBMISSION_PACKAGE and private GitHub repo created.",
])
add_para("2. Aim, objectives and research questions", True, size=14)
add_bullets([
 "Implement classical and deep recommenders; compare under one temporal protocol.",
 "Evaluate accuracy and beyond-accuracy; investigate popularity bias.",
 "Study whether post-hoc debiasing improves diversity without accuracy loss.",
 "Q1 model comparison; Q2 bias; Q3 re-ranking; Q4 seed sensitivity.",
])
add_para("3. System architecture and methodology", True, size=14)
add_para("See Figure 1 (architecture) and Figure 2 (methodology) in the PDF version.")
add_para("4. Literature review and research gap", True, size=14)
add_bullets([l for l in open("literature_review.md", encoding="utf-8").read().splitlines() if l.startswith("|")][2:])
add_para("5. Datasets, algorithms, metrics and setup", True, size=14)
add_table(["Dataset", "Rating >= 4", "Users", "Items"], [["ML-100K","55,375","942","1,447"],["ML-1M","575,281","6,038","3,700"]])
add_para("6. Complete results (11 tables)", True, size=14)
for tbl in result_tables:
    add_para(tbl["title"], True)
    if tbl["headers"]: add_table(tbl["headers"], tbl["rows"])
add_para("7. Diversity, genre, UI and cold start", True, size=14)
add_bullets([
 "ILD: SVD/LightGCN 0.709, SASRec 0.634; top genre Drama for all models.",
 "Streamlit app shows real movie titles and performance cards.",
 "Cold start: popularity fallback until enough history is collected.",
])
add_para("8. Reproducibility, limitations and novelty", True, size=14)
add_bullets([
 "make_report.py, apply_recbole_patches.py, requirements.txt, GPU_SETUP.md.",
 "Limitations: small datasets, three seeds, reduced-budget ML-1M, post-hoc CDR.",
 "CDR is in the Steck/Yang lineage; contribution is rigorous comparison and do-no-harm framing.",
])
d.save(DOCX_OUT)
print("DOCX saved:", DOCX_OUT)
