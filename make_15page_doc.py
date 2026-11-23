"""
Generate a 15-page PDF and DOCX explaining the whole project in simple,
detailed language — one page per topic, from zero to advanced.
"""
import pathlib

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle, Image, Spacer
from reportlab.pdfbase import pdfmetrics

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = pathlib.Path(__file__).resolve().parent
TMP = BASE / "_ppt_tmp"
NAVY = colors.HexColor("#0B3D66")
ORANGE = colors.HexColor("#E07B39")
GREEN = colors.HexColor("#2E8B57")
LIGHT = colors.HexColor("#EAF1F9")


# --------------------------------------------------------------------------- #
# Content: one dict per page
# --------------------------------------------------------------------------- #
PAGES = [
    dict(title="MovieLens Recommender Study",
         subtitle="The whole project explained in 15 simple pages — from zero to advanced",
         paras=[
             "This document explains a complete recommender-systems study. It is written in plain language. Every number in it comes from a real experiment — nothing is guessed or estimated.",
             "The project compares classical machine-learning algorithms with modern deep-learning models for predicting which movie a user will like next. It also studies a problem called popularity bias, where a system keeps recommending only famous movies and ignores the long tail.",
         ],
         table=(["Item", "Value"], [
             ["Main dataset", "MovieLens 100K (and 1M as secondary)"],
             ["Models", "5 required algorithms + ALS + 3 deep models"],
             ["Protocol", "one frozen temporal leave-one-out"],
             ["Seeds", "2026 / 2027 / 2028"],
             ["Target venue", "ICDM 2027 (deadline 6 June 2027)"],
             ["Private repo", "github.com/vivek-vibhuti/movielens-recsys-study"],
         ]),
         note="How to read this document: each page covers one topic. Pages 1–7 explain the setup; pages 8–13 show what we found; pages 14–15 explain how to reproduce and what comes next."),

    dict(title="1. The Problem We Wanted to Solve",
         subtitle="Why do we need recommender systems at all?",
         paras=[
             "Imagine opening a streaming app with thousands of films. You cannot check them all. This is called information overload: there is more choice than any person can inspect.",
             "A recommender system is a machine-learning tool that looks at what you liked before and puts the most suitable items at the top of the list. Good recommendations save time and help users discover films they enjoy.",
             "But there is a catch. Many systems learn from past clicks and ratings, which are dominated by popular items. As a result they keep recommending blockbusters and rarely surface good but lesser-known films. This is popularity bias.",
         ],
         bullets=[
             "Growth of online platforms created huge catalogues.",
             "Users need help finding relevant items quickly.",
             "Machine learning can model preferences from past behaviour.",
             "Accuracy alone is not enough — fairness and coverage matter too.",
         ],
         note="In simple words: we wanted to know which model predicts the next movie best, and whether it recommends a healthy mix of popular and niche films."),

    dict(title="2. Research Questions and Contributions",
         subtitle="What exactly did we set out to do?",
         paras=["We asked four questions. Each one became a part of the study."],
         bullets=[
             "Q1: How do classical algorithms compare with deep models when every model uses the exact same train/validation/test split?",
             "Q2: Do the best accuracy models also have the lowest popularity bias?",
             "Q3: Can a post-hoc re-ranking step improve catalogue coverage without hurting accuracy?",
             "Q4: How much do the conclusions change if we change the random seed?",
         ],
         table=(["Contribution", "What it means"], [
             ["One frozen protocol", "all 9 models use the same split and masks"],
             ["Full comparison", "5 required algorithms + ALS + SASRec/BERT4Rec/LightGCN"],
             ["Honest tuning", "4-point validation grids; test touched once"],
             ["More than accuracy", "coverage, popularity bias, Precision, MAE/RMSE"],
             ["CDR debiasing", "validation-chosen λ, Pareto frontier, bootstrap tests"],
         ]),
         note="Important: CDR is not a brand-new algorithm. It is a careful packaging of known inverse-propensity ideas with a do-no-harm rule and proper testing."),

    dict(title="3. The Golden Rule: Our Frozen Protocol",
         subtitle="The most important methodological choice in the project",
         paras=[
             "Every model was evaluated in exactly the same way. This is what makes the comparison fair. We call it a frozen protocol because we never changed it to favour a model.",
             "For each user we sort their interactions by time. The most recent interaction becomes the test item, the second-most-recent becomes validation, and everything earlier is training. Ties in timestamps are broken by item id so the split is reproducible.",
             "At evaluation time the model ranks all items (full sort). Items the user has already seen are masked out, so the model cannot cheat. We only look at the top 10 items (k=10).",
         ],
         table=(["Rule", "Setting"], [
             ["Feedback", "implicit, rating ≥ 4"],
             ["Train / Valid / Test", "all but last 2 / 2nd-last / last"],
             ["Ranking", "full sort, seen items masked, k = 10"],
             ["Hyperparameters", "chosen on validation only"],
             ["Test", "evaluated exactly once per model"],
         ]),
         note="In simple words: we hide each user's last movie, ask the model to predict it from the past, and never let the model peek at the answer while we tune it."),

    dict(title="4. The Data and How We Prepared It",
         subtitle="MovieLens 100K and MovieLens 1M",
         paras=[
             "We used two public MovieLens datasets. The 100K dataset is our headline dataset because we could run all experiments on it. The 1M dataset is a larger secondary check.",
             "For the main ranking experiment we keep ratings of 4 stars and above. This turns the data into implicit feedback: we only know that a user liked an item, not that they disliked it. Applying this threshold improves ALS accuracy from about 0.083 to 0.100 NDCG, so it is a meaningful choice.",
             "For the secondary rating-prediction experiment we keep all ratings from 1 to 5. This is a different question: how close is the predicted star rating to the real one?",
         ],
         table=(["Dataset", "Raw ratings", "Ratings ≥ 4", "Users", "Items"], [
             ["ML-100K", "100,000", "55,375", "942", "1,447"],
             ["ML-1M", "1,000,209", "575,281", "6,038", "3,700"],
         ]),
         note="Preprocessing steps: read the raw file, keep ratings ≥ 4 (main track), sort each user's items by time, build the sparse user-item matrix, compute popularity from the training split only."),

    dict(title="5. The Algorithms We Compared",
         subtitle="Nine models, from simple baselines to deep learning",
         paras=["We implemented the five algorithms required by the project brief, plus ALS as a strong implicit baseline and three deep models."],
         table=(["Algorithm", "Family", "How it works (plain language)"], [
             ["Popularity", "Baseline", "recommend the globally most-watched movies"],
             ["User-KNN", "Neighbourhood", "find similar users and recommend what they liked"],
             ["Item-KNN", "Neighbourhood", "find similar movies and recommend those"],
             ["SVD", "Matrix factorisation", "compress the user-item matrix into latent factors"],
             ["Hybrid", "Combination", "mix Item-KNN and SVD scores"],
             ["ALS", "Implicit MF", "factorise with confidence weights for positive feedback"],
             ["SASRec", "Sequential deep", "self-attention over the recent movie sequence"],
             ["BERT4Rec", "Sequential deep", "bidirectional Transformer with masked movies"],
             ["LightGCN", "Graph deep", "spread information over the user-movie graph"],
         ]),
         note="The five required algorithms are Popularity, User-KNN, Item-KNN, SVD and Hybrid. All of them are implemented from scratch in numpy/scipy, not just imported from a library."),

    dict(title="6. How We Measured Success",
         subtitle="Accuracy, beyond-accuracy, and rating error",
         paras=[
             "Ranking accuracy asks: was the held-out movie in the top 10? HR@10 says yes/no; NDCG@10 also rewards putting it near position 1; MRR@10 uses the reciprocal rank; Precision@10 is the fraction of the top 10 that is relevant (here HR@10 divided by 10).",
             "Beyond accuracy asks: how diverse is the list? Coverage is the fraction of the catalogue that appears in any top-10 list. Average popularity is the mean training frequency of recommended items (lower is better). Tail percentage is the share from the bottom 20% of items.",
             "Rating prediction asks a different question and uses all ratings 1–5. MAE is the average absolute error; RMSE punishes large errors more strongly.",
         ],
         table=(["Metric", "Better when", "Answers the question"], [
             ["HR / NDCG / MRR", "higher", "did we predict the next item?"],
             ["Precision@10", "higher", "how many top-10 picks are right?"],
             ["Coverage", "higher", "how much of the catalogue is used?"],
             ["AvgPop / Tail%", "lower / higher", "how much popularity bias?"],
             ["MAE / RMSE", "lower", "how wrong are predicted star ratings?"],
         ]),
         note="Key lesson: a model can be accurate and still be heavily biased. That is why we report accuracy and beyond-accuracy in separate tables."),

    dict(title="7. How We Ran the Experiments",
         subtitle="Grids, seeds, hardware and environment",
         paras=[
             "For each deep model we searched a small grid of four validation configurations (learning rate and regularisation/dropout). The best validation configuration was retrained and evaluated on test once.",
             "We repeated every deep model with seeds 2026, 2027 and 2028 so we could report mean and standard deviation. We also repeated the classical baselines over the same seeds.",
             "The heavy runs used a CUDA-enabled PyTorch 2.5.1 in a separate virtual environment on an RTX 4050 (6 GB). RecBole 1.2.1 needed five small compatibility patches, all documented and automated by apply_recbole_patches.py.",
         ],
         table=(["Setting", "Value"], [
             ["Grid", "4 points per model, validation only"],
             ["Seeds", "2026 / 2027 / 2028"],
             ["Bootstrap", "10,000 user resamples"],
             ["GPU", "RTX 4050, CUDA 12.1"],
             ["Software", "Python 3.11, RecBole 1.2.1"],
         ]),
         note="Why a separate virtual environment? The original CPU environment already produced all results. Installing CUDA torch there could have broken it, so the GPU setup lives in .venv-gpu."),

    dict(title="8. Result 1 — Accuracy",
         subtitle="Which model predicts the next movie best?",
         paras=[
             "SASRec is the strongest model on ML-100K. Averaged over three seeds it reaches HR@10 0.1316 and NDCG@10 0.0579. BERT4Rec is close behind, and both beat the classical baseline ALS (HR 0.0888, NDCG 0.0438 averaged over seeds).",
             "One honest negative result: the tuned BERT4Rec scored slightly lower on test than the longer default run's best checkpoint. We kept the protocol-selected number rather than silently replacing it with the better one.",
         ],
         image="acc.png",
         table=(["Model", "HR@10", "NDCG@10"], [
             ["SASRec (tuned, 3 seeds)", "0.1316", "0.0579"],
             ["BERT4Rec (tuned, 3 seeds)", "0.1139", "0.0557"],
             ["LightGCN (tuned, 3 seeds)", "0.1001", "0.0491"],
             ["ALS (3 seeds)", "0.0888", "0.0438"],
             ["Popularity", "0.0584", "0.0282"],
         ]),
         note="Interpretation:Sequential attention models win because they use the order of a user's recent actions. Popularity, which ignores personalisation, is last as expected."),

    dict(title="9. Result 2 — Beyond Accuracy",
         subtitle="Which model recommends a healthier mix of films?",
         paras=[
             "The ranking changes when we look at bias. SASRec and BERT4Rec have the best accuracy and also very low average popularity with high catalogue coverage. LightGCN, despite good accuracy, has the worst coverage (0.077) and the highest average popularity (292).",
             "This is the central finding of the study: accuracy and fairness are different axes. A model that predicts well can still concentrate on blockbusters.",
         ],
         image="bey.png",
         table=(["Model", "Coverage@10", "AvgPop@10"], [
             ["SASRec", "0.4814", "135.64"],
             ["BERT4Rec", "0.3833", "151.00"],
             ["ALS", "0.4112", "147.28"],
             ["LightGCN", "0.0767", "291.65"],
             ["Popularity", "0.0442", "311.99"],
         ]),
         note="In simple words: LightGCN keeps recommending the same famous movies, so only a small part of the catalogue ever appears in the top-10 lists."),

    dict(title="10. Our New Contribution — CDR",
         subtitle="Calibrated Debiasing Re-ranking, explained simply",
         paras=[
             "CDR is a post-processing step. It takes the scores a trained model already produced and multiplies each item's score by a factor that depends on how popular that item is. Popular items get pushed down; niche items get a small boost. No retraining is needed.",
             "The formula is: new score = old score × (reference popularity / item popularity) raised to the power λ. When λ = 0 nothing changes. Larger λ means stronger debiasing.",
             "The important part is how λ is chosen. We use a do-no-harm rule: take the largest λ whose NDCG loss on the VALIDATION split is at most 1%. Only that λ is applied to the test split, once.",
         ],
         table=(["Operator", "Formula", "Idea"], [
             ["cdr", "s × (p_ref/p)^λ", "multiplicative (our main method)"],
             ["addpen", "s − λ·log(p)", "subtract a popularity penalty"],
             ["expo", "s / p^λ", "exposure-style penalty"],
         ]),
         note="Analogy: imagine a shop assistant who usually shows only best-sellers. CDR gently asks the assistant to also show some lesser-known items, as long as the customer still finds what they want."),

    dict(title="11. Result 3 — Debiasing and the Pareto Frontier",
         subtitle="Can we improve fairness without losing accuracy?",
         paras=[
             "Yes — with the clean protocol (λ chosen on validation), SASRec's exposure-style re-ranking at λ = 0.05 raises coverage by +0.0472 with p < 0.001, while the NDCG change is not significant. LightGCN's CDR at λ = 0.3 raises coverage by +0.0270, also with p < 0.001 and no significant NDCG loss.",
             "For the tuned BERT4Rec the do-no-harm rule selects λ = 0: no multiplicative debiasing is safe. The additive ablation still gives a small coverage gain (+0.0072, p < 0.001). We report this honestly.",
         ],
         image="pareto.png",
         table=(["Model / operator", "λ", "Coverage gain", "p"], [
             ["SASRec expo", "0.05", "+0.0472", "<0.001"],
             ["LightGCN cdr", "0.3", "+0.0270", "<0.001"],
             ["BERT4Rec cdr", "0", "0", "1.0"],
             ["BERT4Rec addpen", "0.02", "+0.0072", "<0.001"],
         ]),
         note="The Pareto chart shows the trade-off: moving right means less popularity bias, moving up means more accuracy. A good λ keeps you high while moving left."),

    dict(title="12. Are the Differences Real?",
         subtitle="Seed variance and paired significance tests",
         paras=[
             "A single training run can be lucky or unlucky. We therefore repeated each deep model with three seeds. The spread is small for SASRec and BERT4Rec (about ±0.001 NDCG) and larger for LightGCN (±0.0029).",
             "We also ran a paired bootstrap over the same 942 test users, 10,000 times. SASRec beats BERT4Rec on HR@10 (+0.0177, p = 0.032) and beats LightGCN on HR@10 (+0.0315, p = 0.0066). NDCG differences are not statistically significant.",
         ],
         image="seeds.png",
         table=(["Comparison", "ΔHR@10", "p", "Significant?"], [
             ["SASRec vs BERT4Rec", "+0.0177", "0.032", "yes"],
             ["SASRec vs LightGCN", "+0.0315", "0.0066", "yes"],
             ["BERT4Rec vs LightGCN", "+0.0138", "0.226", "no"],
         ]),
         note="In simple words: a p-value below 0.05 means the difference is unlikely to be a fluke of which users happened to be in the test set. Our clearest differences are on HR and beyond-accuracy, not NDCG."),

    dict(title="13. How to Reproduce Everything",
         subtitle="Files, scripts and environment",
         paras=[
             "The project folder contains all scripts, all raw result files, the generated tables and figures, the report, this presentation-style document, and a clean SUBMISSION_PACKAGE folder.",
             "To rebuild the tables and charts, run make_report.py. To rebuild this document, run make_15page_doc.py; to rebuild the slides, run make_ppt.py. The private GitHub repository is the canonical copy.",
         ],
         table=(["Folder / file", "Contains"], [
             ["recsys_eval.py", "5 required algorithms + ALS, from scratch"],
             ["recbole_tune.py / tune_seed.py", "validation grids and seed runs"],
             ["debias_layer.py", "CDR + ablations + bootstrap"],
             ["make_report.py", "11 tables + 3 charts + report injection"],
             ["SUBMISSION_PACKAGE/", "clean submission copy + README"],
             ["README.md", "comparison of improved vs novel"],
         ]),
         note="Reproducibility checklist: pinned requirements.txt, automated RecBole patches, GPU setup guide, exact commands in the report's Reproduction section, and a private GitHub repo at commit 4cd13f0 / newer."),

    dict(title="14. Conclusion, Limitations and Future Work",
         subtitle="What we learned and where the project goes next",
         paras=[
             "SASRec is the best model on ML-100K for both accuracy and beyond-accuracy. CDR and its exposure-style ablation can significantly improve catalogue coverage at no significant accuracy cost, provided λ is chosen on validation. Seed variance is large enough that single-seed claims should be avoided.",
             "Honest limitations: the datasets are small and old, only three seeds were used, the Transformer grids are modest, the ML-1M deep runs used reduced budgets, and CDR is post-hoc rather than a new learning algorithm.",
         ],
         bullets=[
             "Next step 1: stronger debiasing baselines (learned re-ranker, head/tail user fairness).",
             "Next step 2: IEEE 2-column 10-page formatting, BibTeX, anonymised PDF.",
             "Next step 3: final number cross-check, then submit to ICDM 2027 or a workshop.",
             "Framing: present a rigorous empirical study with a do-no-harm debiasing add-on — not a novelty overclaim.",
         ],
         note="Final thought: the main contribution is trustworthiness — one protocol, validation-only tuning, multiple seeds, significance tests, and full reproducibility. That is what makes the work submission-shaped."),
]


# --------------------------------------------------------------------------- #
# PDF renderer (one physical page per spec)
# --------------------------------------------------------------------------- #
def build_pdf(path):
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader

    c = canvas.Canvas(str(path), pagesize=A4)
    W, H = A4
    left, right = 18 * mm, W - 18 * mm
    y_top = H - 22 * mm

    def wrap(text, max_chars):
        words = text.split()
        lines, cur = [], ""
        for w in words:
            if len(cur) + len(w) + 1 > max_chars:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lines.append(cur)
        return lines

    for pg in PAGES:
        y = y_top
        # heading band
        c.setFillColor(NAVY); c.rect(left - 6 * mm, y - 4 * mm, (right - left) + 12 * mm, 16 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 17)
        c.drawString(left, y + 4 * mm, pg["title"][:80])
        y -= 20 * mm
        if pg.get("subtitle"):
            c.setFillColor(ORANGE); c.setFont("Helvetica-Bold", 10.5)
            for ln in wrap(pg["subtitle"], 100):
                c.drawString(left, y, ln); y -= 5 * mm
            y -= 2 * mm

        c.setFillColor(colors.HexColor("#222222"))
        for p in pg.get("paras", []):
            c.setFont("Helvetica", 10.3)
            for ln in wrap(p, 108):
                c.drawString(left, y, ln); y -= 4.8 * mm
            y -= 2.5 * mm

        if pg.get("image"):
            ip = TMP / pg["image"]
            if ip.exists():
                c.drawImage(ImageReader(str(ip)), left, y - 45 * mm, width=90 * mm, height=45 * mm)
                y -= 48 * mm

        for b in pg.get("bullets", []):
            c.setFont("Helvetica", 10.3)
            lines = wrap(b, 102)
            c.drawString(left, y, "• " + lines[0]); y -= 4.8 * mm
            for ln in lines[1:]:
                c.drawString(left + 4 * mm, y, ln); y -= 4.8 * mm

        if pg.get("table"):
            headers, rows = pg["table"]
            colw = [(right - left) / len(headers)] * len(headers)
            data = [[Paragraph(h, ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.white)) for h in headers]]
            for r in rows:
                data.append([Paragraph(str(x), ParagraphStyle("b", fontName="Helvetica", fontSize=8.3)) for x in r])
            t = Table(data, colWidths=colw)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C8D8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]))
            tw, th = t.wrap(0, 0)
            t.drawOn(c, left, y - th)
            y -= th + 4 * mm

        if pg.get("note"):
            c.setFillColor(LIGHT)
            note_lines = wrap(pg["note"], 105)
            box_h = 6 * mm + 4.6 * mm * len(note_lines)
            c.rect(left, y - box_h, right - left, box_h, stroke=0, fill=1)
            c.setFillColor(colors.HexColor("#8B4513")); c.setFont("Helvetica-Bold", 9)
            yy = y - 5 * mm
            for ln in note_lines:
                c.drawString(left + 3 * mm, yy, ln); yy -= 4.6 * mm

        c.setFillColor(colors.HexColor("#666666")); c.setFont("Helvetica", 8)
        c.drawString(left, 10 * mm, "MovieLens recommender study · explained in 15 pages · generated by make_15page_doc.py")
        c.drawRightString(right, 10 * mm, f"Page {PAGES.index(pg)+1} / 15")
        c.showPage()
    c.save()
    print(f"PDF saved: {path}")


# --------------------------------------------------------------------------- #
# DOCX renderer
# --------------------------------------------------------------------------- #
def build_docx(path):
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Calibri"; st.font.size = Pt(10.5)
    st.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    for s in d.sections:
        s.top_margin = Inches(0.7); s.bottom_margin = Inches(0.7)
        s.left_margin = Inches(0.8); s.right_margin = Inches(0.8)

    for i, pg in enumerate(PAGES):
        h = d.add_heading(pg["title"], level=1)
        for r in h.runs:
            r.font.color.rgb = RGBColor(0x0B, 0x3D, 0x66)
        if pg.get("subtitle"):
            p = d.add_paragraph(pg["subtitle"])
            for r in p.runs:
                r.bold = True; r.font.color.rgb = RGBColor(0xE0, 0x7B, 0x39)
        for para in pg.get("paras", []):
            d.add_paragraph(para)
        if pg.get("image"):
            ip = TMP / pg["image"]
            if ip.exists():
                d.add_picture(str(ip), width=Inches(4.8))
        for b in pg.get("bullets", []):
            d.add_paragraph(b, style="List Bullet")
        if pg.get("table"):
            headers, rows = pg["table"]
            t = d.add_table(rows=1, cols=len(headers)); t.style = "Light Grid Accent 1"
            for j, hd in enumerate(headers):
                c = t.rows[0].cells[j]; c.text = hd
                for p in c.paragraphs:
                    for r in p.runs: r.bold = True
            for row in rows:
                cells = t.add_row().cells
                for j, v in enumerate(row):
                    cells[j].text = str(v)
        if pg.get("note"):
            p = d.add_paragraph("NOTE: " + pg["note"])
            for r in p.runs:
                r.italic = True; r.font.color.rgb = RGBColor(0x8B, 0x45, 0x13)
        if i < len(PAGES) - 1:
            d.add_page_break()
    d.save(path)
    print(f"DOCX saved: {path}")


build_pdf(BASE / "Project_Explanation_15_Pages.pdf")
build_docx(BASE / "Project_Explanation_15_Pages.docx")
