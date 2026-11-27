"""15-slide PPT following the exact format of 'How to prepare slides.pptx'."""
import pathlib

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = pathlib.Path(__file__).resolve().parent
TMP = BASE / "_ppt_tmp"
OUT = BASE / "Project_Slides_15_Format.pptx"

NAVY = RGBColor(0x0B, 0x3D, 0x66)
BLUE = RGBColor(0x0B, 0x5C, 0xAD)
ORANGE = RGBColor(0xE0, 0x7B, 0x39)
GREEN = RGBColor(0x2E, 0x8B, 0x57)
GREY = RGBColor(0x55, 0x55, 0x55)
LIGHT = RGBColor(0xEA, 0xF1, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

def slide():
    return prs.slides.add_slide(BLANK)

def bg(s, color=WHITE):
    s.background.fill.solid(); s.background.fill.fore_color.rgb = color

def box(s, x, y, w, h, color, line=None):
    sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb = line
    return sh

def txt(s, x, y, w, h, t, size=17, bold=False, color=NAVY,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = t
    r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    r.font.name = "Calibri"
    return tb

def bl(s, x, y, w, h, items, size=15, color=NAVY, gap=5):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = it; p.font.size = Pt(size); p.font.color.rgb = color
        p.space_after = Pt(gap)
    return tb

def head(s, title, n, sub=None):
    box(s, 0, 0, 13.333, 1.0, NAVY)
    txt(s, 0.55, 0.16, 12.0, 0.6, title, 24, True, WHITE)
    if sub:
        txt(s, 0.58, 0.68, 12.0, 0.25, sub, 11, False, RGBColor(0xCF,0xE0,0xF0))
    box(s, 0, 7.15, 13.333, 0.35, LIGHT)
    txt(s, 0.55, 7.17, 10, 0.25, "Comparative Analysis of ML Techniques for Personalized Movie Recommendation", 8.5, False, GREY)
    txt(s, 12.4, 7.17, 0.5, 0.25, str(n), 10, True, NAVY, PP_ALIGN.RIGHT)

def tbl(s, x, y, w, headers, rows, widths=None, fs=11, hfs=10):
    shape = s.shapes.add_table(len(rows)+1, len(headers), Inches(x), Inches(y), Inches(w), Inches(0.33*(len(rows)+1)))
    t = shape.table
    if widths:
        for i, cw in enumerate(widths): t.columns[i].width = Inches(cw)
    for j, h in enumerate(headers):
        c = t.cell(0,j); c.text = h; c.fill.solid(); c.fill.fore_color.rgb = BLUE
        for p in c.text_frame.paragraphs:
            p.font.size = Pt(hfs); p.font.bold = True; p.font.color.rgb = WHITE
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            c = t.cell(i,j); c.text = str(v); c.fill.solid()
            c.fill.fore_color.rgb = LIGHT if i % 2 == 0 else WHITE
            for p in c.text_frame.paragraphs:
                p.font.size = Pt(fs); p.font.color.rgb = NAVY
    return t

def img(s, name, x, y, w, h):
    p = TMP / name
    if p.exists(): s.shapes.add_picture(str(p), Inches(x), Inches(y), Inches(w), Inches(h))

def note(s, x, y, w, h, t):
    box(s, x, y, w, h, LIGHT)
    txt(s, x+0.15, y+0.12, w-0.3, h-0.2, t, 12, False, RGBColor(0x8B,0x45,0x13))

# ---------- 1. Title ----------
s = slide(); bg(s, NAVY)
box(s, 0, 0, 13.333, 0.25, ORANGE)
txt(s, 0.9, 1.1, 11.6, 1.6, "Comparative Analysis of Machine Learning Techniques\nfor Personalized Movie Recommendation", 31, True, WHITE)
txt(s, 0.9, 3.0, 11.0, 0.4, "Area of research: Recommender Systems / Machine Learning", 16, False, RGBColor(0xCF,0xE0,0xF0))
box(s, 0.9, 3.8, 5.4, 0.06, ORANGE)
txt(s, 0.9, 4.2, 5.6, 1.6, "Student Name\nVivek Vibhuti\n\nReg. Number\n[to be filled]", 16, False, WHITE)
txt(s, 7.0, 4.2, 5.4, 1.6, "Guide's Name\n[to be filled]\n\nCo-guide Name\n[to be filled]", 16, False, WHITE)
txt(s, 0.9, 6.3, 11.5, 0.4, "B.Tech project presentation · MovieLens 100K / 1M · ICDM 2027 preparation", 12, False, RGBColor(0xA8,0xC4,0xDE))
txt(s, 12.4, 7.17, 0.5, 0.25, "1", 10, True, WHITE, PP_ALIGN.RIGHT)

# ---------- 2. Contents ----------
s = slide(); head(s, "Contents", 2)
items = [
 "Background on area research (Stress on basics/definition)",
 "Critical findings from the review",
 "Problem Definition/Area of focus/Research Gap",
 "Motivation/ Importance/Significance of addressing the problem/Need of study",
 "Issues and challenges / problems to be solved/ problems need to focus",
 "Objective of the work/ Aim of study/Area the scholar will be contributing his or her research work (specific)",
 "Methodology /Approach",
 "Tentative Roadmap/ Tentative Work Plan (year wise planning)/ Content with time frame",
 "Works completed (multi-slides, where the student try to explain the work accomplished till date)",
 "Reference",
 "Publication",
 "Acknowledgement",
]
bl(s, 0.7, 1.3, 12.0, 5.7, [f"{i+1}. {it}" for i, it in enumerate(items)], size=14, gap=4)

# ---------- 3. Background ----------
s = slide(); head(s, "1. Background on area research", 3, "Stress on basics and definitions")
bl(s, 0.7, 1.35, 6.0, 5.5, [
 "Recommender system: software that predicts which items a user will like and ranks them.",
 "Explicit feedback: star ratings (1-5). Implicit feedback: clicks, views, ratings >= 4.",
 "MovieLens is a standard benchmark: 100K (100,000 ratings) and 1M (1,000,209 ratings).",
 "Classical ML: Popularity, KNN, SVD, matrix factorisation (ALS), hybrids.",
 "Deep learning: sequential models (SASRec, BERT4Rec) and graph models (LightGCN).",
 "Evaluation: HR@10, NDCG@10, MRR@10, Precision@10, coverage, popularity bias.",
], size=15)
box(s, 7.0, 1.5, 5.5, 4.8, LIGHT)
txt(s, 7.3, 1.8, 4.9, 0.5, "Key definitions", 18, True, NAVY)
bl(s, 7.3, 2.5, 4.9, 3.5, [
 "Top-N recommendation: produce an ordered list of N items.",
 "Temporal leave-one-out: hide the last item to test prediction of the 'next' item.",
 "Popularity bias: over-recommending famous items.",
 "Beyond-accuracy: metrics other than prediction quality.",
], size=14)

# ---------- 4. Critical findings ----------
s = slide(); head(s, "2. Critical findings from the review", 4)
tbl(s, 0.6, 1.3, 12.1,
    ["Author/Year", "Method", "Dataset", "Major finding", "Limitation"],
    [["Hu 2008", "ALS", "implicit data", "confidence weighting helps", "accuracy only"],
     ["Cremonesi 2010", "PureSVD", "MovieLens", "simple SVD is strong", "no temporal protocol"],
     ["Kang 2018", "SASRec", "MovieLens, Amazon", "self-attention wins", "accuracy only"],
     ["Sun 2019", "BERT4Rec", "4 datasets", "bidirectional helps", "no bias analysis"],
     ["He 2020", "LightGCN", "Amazon, MovieLens", "simplified GCN improves CF", "popularity not studied"],
     ["Steck 2018", "Calibrated recs", "industry logs", "post-processing works", "genre calibration"],
     ["Yang 2018", "IPS", "implicit data", "propensity debiases eval", "evaluation only"]],
    widths=[1.7, 1.7, 2.0, 3.8, 2.9], fs=10, hfs=9.5)
note(s, 0.6, 5.7, 12.1, 1.2, "Critical finding: most prior work reports accuracy under different splits, with single seeds and little bias or significance analysis.")

# ---------- 5. Problem / gap ----------
s = slide(); head(s, "3. Problem definition / Research gap", 5)
txt(s, 0.7, 1.35, 12.0, 0.7, "Problem: how to compare recommenders fairly and measure quality beyond accuracy?", 17, True, NAVY)
bl(s, 0.7, 2.2, 6.0, 4.5, [
 "Existing studies focus mainly on accuracy.",
 "They use different train/test protocols.",
 "Most report single-seed results.",
 "Popularity bias and coverage are rarely analysed.",
 "Statistical significance is rarely tested.",
 "Reproducibility is often incomplete.",
], size=15)
box(s, 7.0, 2.2, 5.6, 4.5, LIGHT)
txt(s, 7.3, 2.5, 5.0, 0.5, "Our research gap", 18, True, GREEN)
bl(s, 7.3, 3.1, 5.0, 3.4, [
 "One frozen temporal protocol for all models.",
 "Classical + sequential + graph models together.",
 "Accuracy AND beyond-accuracy metrics.",
 "Three seeds + paired bootstrap tests.",
 "Post-hoc debiasing with Pareto analysis.",
], size=14)

# ---------- 6. Motivation ----------
s = slide(); head(s, "4. Motivation / Need of study", 6)
bl(s, 0.7, 1.4, 6.0, 5.2, [
 "Users face information overload in large catalogues.",
 "Recommendations save time and improve discovery.",
 "Accuracy alone hides popularity bias and poor coverage.",
 "Unfair comparisons waste effort and mislead deployment.",
 "A reproducible protocol increases trust in results.",
], size=16)
box(s, 7.0, 1.5, 5.5, 4.8, RGBColor(0xFD,0xF3,0xEA))
txt(s, 7.3, 1.8, 4.9, 0.5, "Significance", 18, True, ORANGE)
bl(s, 7.3, 2.5, 4.9, 3.5, [
 "Practical: choose a model that is accurate and diverse.",
 "Academic: a clean comparison framework.",
 "For B.Tech evaluation: demonstrable software + rigorous experiments.",
 "For ICDM 2027: honest empirical contribution.",
], size=14)

# ---------- 7. Issues ----------
s = slide(); head(s, "5. Issues and challenges", 7)
tbl(s, 0.7, 1.4, 11.9, ["Issue", "Why it is hard", "How we address it"],
    [["Cold-start users", "little history for sequential models", "discussed as limitation"],
     ["Cold-start movies", "no similarity/embedding history", "content-based is future work"],
     ["Popularity bias", "head items dominate training", "coverage, AvgPop, Tail%, CDR"],
     ["Protocol inconsistency", "different splits per paper", "one frozen protocol"],
     ["Seed sensitivity", "single runs can be lucky", "3 seeds + bootstrap"],
     ["Evaluation cost", "full-sort over all items", "GPU venv + cached scores"],
     ["Timestamp ties", "same-second ratings", "tie-break by item id"]],
    widths=[2.6, 4.6, 4.7], fs=11)

# ---------- 8. Objectives ----------
s = slide(); head(s, "6. Objectives of the work", 8)
bl(s, 0.8, 1.5, 11.8, 5.3, [
 "To implement classical and deep-learning-based movie recommendation algorithms.",
 "To compare their recommendation performance using a common temporal evaluation protocol.",
 "To evaluate recommendation quality using both accuracy and beyond-accuracy metrics.",
 "To investigate popularity bias and catalogue coverage in movie recommendations.",
 "To study whether post-hoc debiasing can improve recommendation diversity without significantly reducing accuracy.",
], size=18, gap=12)
note(s, 0.8, 6.1, 11.8, 0.7, "These five objectives are stated explicitly in the report and were used to structure all experiments.")

# ---------- 9. Methodology ----------
s = slide(); head(s, "7. Methodology / Approach", 9)
img(s, "methodology.png", 0.6, 1.4, 12.1, 5.0)
note(s, 0.8, 6.4, 11.8, 0.55, "Pipeline: preprocess -> temporal split -> train 9 models -> validation-only grid -> test once -> metrics + bootstrap -> CDR (lambda from validation).")

# ---------- 10. Roadmap ----------
s = slide(); head(s, "8. Tentative roadmap / work plan", 10)
tbl(s, 0.7, 1.4, 11.9, ["Period", "Planned / actual work", "Status"],
    [["Sep-Nov 2026", "literature, baselines, protocol", "DONE"],
     ["Nov 2026", "deep models, grids, 3 seeds, significance", "DONE"],
     ["Nov 2026", "CDR, ablations, Pareto, validation lambda", "DONE"],
     ["Nov 2026", "architecture, UI, cold start, diversity, genre", "DONE"],
     ["Dec 2026-Feb 2027", "stronger debiasing baselines (optional)", "TO DO"],
     ["Mar-Apr 2027", "IEEE 10-page formatting, BibTeX, anonymisation", "TO DO"],
     ["May 2027", "final cross-check and camera-ready PDF", "TO DO"],
     ["6 Jun 2027", "ICDM 2027 submission deadline", "TARGET"]],
    widths=[2.7, 7.0, 2.2], fs=11)
note(s, 0.7, 5.9, 11.9, 0.9, "The project is ahead of schedule: all experimental work is complete; only presentation and submission tasks remain.")

# ---------- 11. Works completed 1 ----------
s = slide(); head(s, "9. Works completed (1/3): system design", 11)
img(s, "architecture.png", 3.6, 1.3, 6.1, 5.4)
note(s, 0.7, 6.5, 11.9, 0.5, "Completed: architecture diagram, methodology flowchart, 9 algorithms, frozen protocol and full reproducibility artifacts.")

# ---------- 12. Works completed 2 ----------
s = slide(); head(s, "9. Works completed (2/3): main results", 12)
tbl(s, 0.6, 1.3, 12.1, ["Model", "HR@10", "NDCG@10", "Prec@10", "Coverage", "AvgPop", "Time"],
    [["SASRec", "0.1316", "0.0579", "0.0132", "0.4814", "135.64", "559 s"],
     ["BERT4Rec", "0.1139", "0.0557", "0.0114", "0.3833", "151.00", "556 s"],
     ["LightGCN", "0.1001", "0.0491", "0.0100", "0.0767", "291.65", "97 s"],
     ["ALS", "0.0888", "0.0438", "0.0089", "0.4131", "148.00", "2.81 s"],
     ["User-KNN", "0.0945", "0.0427", "0.0094", "0.2122", "211.54", "0.16 s"],
     ["SVD", "0.0892", "0.0404", "0.0089", "0.2764", "174.40", "0.15 s"],
     ["Hybrid", "0.0892", "0.0410", "0.0089", "0.2232", "188.24", "0.31 s"],
     ["Item-KNN", "0.0743", "0.0359", "0.0074", "0.0968", "262.72", "0.25 s"],
     ["Popularity", "0.0584", "0.0282", "0.0058", "0.0442", "311.99", "0.00 s"]],
    widths=[2.0, 1.4, 1.5, 1.4, 1.5, 1.6, 1.7], fs=9.5, hfs=9)
note(s, 0.6, 5.9, 12.1, 0.9, "SASRec is best on accuracy and coverage. LightGCN is cheaper but has the worst coverage. 3 seeds, validation-only tuning, test once.")

# ---------- 13. Works completed 3 ----------
s = slide(); head(s, "9. Works completed (3/3): debiasing & extras", 13)
tbl(s, 0.6, 1.3, 6.0, ["Model/op", "lambda", "Cov gain", "p"],
    [["SASRec expo", "0.05", "+0.0472", "<0.001"],
     ["LightGCN cdr", "0.3", "+0.0270", "<0.001"],
     ["BERT4Rec cdr", "0", "0", "1.0"],
     ["BERT4Rec addpen", "0.02", "+0.0072", "<0.001"]],
    widths=[2.1, 0.9, 1.5, 1.5], fs=9.5)
tbl(s, 6.8, 1.3, 5.9, ["Model", "ILD", "Genre top", "Time"],
    [["Popularity", "0.682", "Drama", "0.00"],
     ["SVD", "0.709", "Drama", "0.15"],
     ["SASRec", "0.634", "Drama", "559"],
     ["BERT4Rec", "0.665", "Drama", "556"],
     ["LightGCN", "0.710", "Drama", "97"]],
    widths=[1.8, 1.2, 1.6, 1.3], fs=9.5)
img(s, "pareto.png", 1.8, 3.4, 9.7, 3.2)
note(s, 0.6, 6.5, 12.1, 0.45, "Extras completed: Streamlit UI, cold-start discussion, ILD, genre analysis, efficiency table, 11 tables, 4 charts, private repo.")

# ---------- 14. References ----------
s = slide(); head(s, "10. Reference", 14)
refs = [
 "Hu, Koren & Volinsky (2008), ICDM - ALS implicit MF",
 "Cremonesi, Koren & Turrin (2010), RecSys - PureSVD",
 "Kang & McAuley (2018), ICDM - SASRec",
 "Sun et al. (2019), CIKM - BERT4Rec",
 "He et al. (2020), SIGIR - LightGCN",
 "Steck (2018), RecSys - Calibrated recommendations",
 "Yang et al. (2018), RecSys - IPS evaluation",
 "Abdollahpouri et al. (2020), RecSys - popularity bias",
 "Schnabel et al. (2016), ICML - debiasing",
 "Zhao et al. (2021), CIKM - RecBole",
 "Xu et al. (2023), SIGIR - RecBole 1.2.1",
]
bl(s, 0.8, 1.4, 12.0, 5.3, refs, size=14, gap=5)
note(s, 0.8, 6.3, 12.0, 0.55, "All 11 references are verified and listed with URLs/DOIs in the report's References section.")

# ---------- 15. Publication & Acknowledgement ----------
s = slide(); head(s, "11. Publication & 12. Acknowledgement", 15)
box(s, 0.7, 1.4, 6.0, 4.9, LIGHT)
txt(s, 1.0, 1.7, 5.4, 0.5, "Publication status", 18, True, NAVY)
bl(s, 1.0, 2.4, 5.4, 3.5, [
 "Target: ICDM 2027 (deadline 6 June 2027).",
 "Manuscript skeleton and abstract ready.",
 "Not yet submitted; formatting pending.",
 "Backup: ICDM workshop / applied track.",
 "Code and data in a private GitHub repo.",
], size=14)
box(s, 6.9, 1.4, 5.7, 4.9, RGBColor(0xFD,0xF3,0xEA))
txt(s, 7.2, 1.7, 5.1, 0.5, "Acknowledgement", 18, True, ORANGE)
bl(s, 7.2, 2.4, 5.1, 3.5, [
 "Thank you to ma'am for the detailed format and guidance.",
 "Thanks to the project group for discussions.",
 "Thanks to the MovieLens and RecBole communities.",
 "Thanks to the open-source Python ecosystem.",
], size=14)
note(s, 0.7, 6.4, 11.9, 0.55, "What is left: IEEE formatting, BibTeX, anonymised PDF and the final number cross-check before submission.")

prs.save(OUT)
print(f"Saved: {OUT} ({OUT.stat().st_size/1024:.0f} KB, {len(prs.slides._sldIdLst)} slides)")
