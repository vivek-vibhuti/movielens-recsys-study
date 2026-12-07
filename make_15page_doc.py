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
             "This document explains a complete recommender-systems study in plain language. Every number comes from a real experiment — nothing is guessed or estimated.",
             "It compares classical machine-learning algorithms with deep-learning models for predicting which movie a user will like next, and studies popularity bias: the tendency to recommend only famous movies.",
         ],
         table=(["Item", "Value"], [
             ["Main dataset", "MovieLens 100K (and 1M as secondary)"],
             ["Models", "5 required algorithms + ALS + 3 deep models"],
             ["Protocol", "one frozen temporal leave-one-out"],
             ["Seeds", "2026 / 2027 / 2028"],
             ["Target venue", "ICDM 2027 (deadline 6 June 2027)"],
             ["Private repo", "github.com/vivek-vibhuti/movielens-recsys-study"],
         ]),
         note="Each page covers one topic. Pages 1-7 explain the setup; pages 8-13 show results; page 14 explains reproduction and what comes next."),

    dict(title="1. The Problem We Wanted to Solve",
         subtitle="Why do we need recommender systems at all?",
         paras=[
             "Imagine a streaming app with thousands of films. You cannot inspect them all. This is information overload: more choice than any person can check.",
             "A recommender system is a machine-learning tool that learns from what you liked and puts the most suitable items near the top. It saves time and helps discovery.",
             "The catch: many systems learn from past clicks dominated by popular items, so they keep recommending blockbusters and ignore good lesser-known films. This is popularity bias.",
         ],
         bullets=[
             "Growth of online platforms created huge catalogues.",
             "Users need help finding relevant items quickly.",
             "Machine learning can model preferences from past behaviour.",
             "Accuracy alone is not enough — fairness and coverage matter too.",
         ],
         note="In simple words: we wanted to know which model predicts the next movie best, and whether it recommends a healthy mix of popular and niche films."),

    dict(title="2. Explicit Objectives and Research Questions",
         subtitle="Objectives stated formally for the B.Tech report and the IEEE paper",
         paras=[
             "The research questions were Q1: how do classical and deep models compare under one protocol? Q2: do accurate models also reduce popularity bias? Q3: can post-hoc re-ranking improve diversity without losing accuracy? Q4: how much do conclusions depend on the random seed?",
             "For a formal academic project, the objectives are stated explicitly below.",
         ],
         bullets=[
             "To implement classical and deep-learning-based movie recommendation algorithms.",
             "To compare their recommendation performance using a common temporal evaluation protocol.",
             "To evaluate recommendation quality using both accuracy and beyond-accuracy metrics.",
             "To investigate popularity bias and catalogue coverage in movie recommendations.",
             "To study whether post-hoc debiasing improves diversity without significantly reducing accuracy.",
         ],
         note="These five objectives match the guide's format exactly and are used to structure all experiments."),

    dict(title="3. System Architecture Diagram",
         subtitle="The most important missing visual in the project review",
         paras=[
             "The diagram shows the complete flow: raw MovieLens data becomes a user-movie matrix, models produce a top-10 list, evaluation measures accuracy and bias, and CDR re-ranking produces the final recommendation.",
         ],
         images=[("architecture.png", 110, 145)],
         bullets=[
             "MovieLens Dataset → Data Cleaning & Preprocessing.",
             "User-Movie Interaction Matrix → Train / Validation / Test Split.",
             "Nine recommendation models → Top-N Recommendation (k=10).",
             "Evaluation: HR, NDCG, MRR, Precision, Coverage, AvgPop, Tail%.",
             "Debiasing / CDR Re-ranking → Final Recommendation.",
         ],
         note="This diagram makes the pipeline understandable during the viva and review."),

    dict(title="4. Methodology Flowchart and Frozen Protocol",
         subtitle="Every model follows exactly the same steps",
         paras=[
             "The protocol is frozen: it never changes to favour a model. It is implemented twice, once in our own code and once in RecBole, and the two implementations agree.",
         ],
         images=[("methodology.png", 130, 52)],
         table=(["Rule", "Setting"], [
             ["Feedback", "implicit, rating >= 4 (main track)"],
             ["Split", "per-user temporal leave-one-out"],
             ["Train / Valid / Test", "all but last 2 / 2nd-last / last"],
             ["Ranking", "full sort, seen items masked, k = 10"],
             ["Tuning / Test", "validation only / test once"],
         ]),
         note="Ties in timestamps are broken by item id, so the split is reproducible."),

    dict(title="5. Literature Review and Research Gap",
         subtitle="Critical findings from the reviewed papers",
         paras=[
             "The table summarises representative papers. Each row records the method, dataset, main finding and limitation.",
         ],
         table=(["Author/Year", "Method", "Finding", "Limitation"], [
             ["Hu 2008", "ALS", "confidence weighting helps", "accuracy only"],
             ["Cremonesi 2010", "PureSVD", "strong baseline", "no temporal split"],
             ["Kang 2018", "SASRec", "self-attention wins", "accuracy only"],
             ["Sun 2019", "BERT4Rec", "bidirectional helps", "no bias analysis"],
             ["He 2020", "LightGCN", "simpler GCN improves CF", "popularity unstudied"],
             ["Steck 2018", "Calibration", "post-processing works", "genre calibration"],
             ["Yang 2018", "IPS", "propensity debiases eval", "evaluation only"],
         ]),
         bullets=[
             "Research gap: most studies focus mainly on accuracy and use different protocols.",
             "They report single-seed results with limited popularity-bias analysis.",
             "Significance testing and reproducibility are often incomplete.",
             "Our contribution: frozen protocol, nine models, 3 seeds, beyond-accuracy metrics, bootstrap, CDR with Pareto and do-no-harm rule.",
         ],
         note="Research Gap → Contribution is the strongest part of the project and is now stated explicitly."),

    dict(title="6. Datasets and Algorithms Covered",
         subtitle="MovieLens data and all nine recommendation approaches",
         paras=["MovieLens 100K is the headline dataset; MovieLens 1M is a secondary check."],
         tables=[
             (["Dataset", "Raw ratings", "Rating >= 4", "Users", "Items"], [
                 ["ML-100K", "100,000", "55,375", "942", "1,447"],
                 ["ML-1M", "1,000,209", "575,281", "6,038", "3,700"],
             ]),
             (["Algorithm", "Family", "Plain-language description"], [
                 ["Popularity", "baseline", "globally most-watched movies"],
                 ["User-KNN", "neighbourhood", "similar users' liked movies"],
                 ["Item-KNN", "neighbourhood", "movies similar to those liked"],
                 ["SVD", "matrix factorisation", "truncated SVD of binary matrix"],
                 ["Hybrid", "combination", "z-scored ItemKNN + SVD blend"],
                 ["ALS", "implicit MF", "confidence-weighted factorisation"],
                 ["SASRec", "sequential deep", "unidirectional self-attention"],
                 ["BERT4Rec", "sequential deep", "bidirectional masked-item Transformer"],
                 ["LightGCN", "graph deep", "bipartite graph convolution"],
             ]),
         ],
         note="The five required algorithms are Popularity, User-KNN, Item-KNN, SVD and Hybrid; all are implemented from scratch."),

    dict(title="7. Metrics and Experimental Setup",
         subtitle="How success was measured and how experiments were run",
         paras=["Accuracy and beyond-accuracy are reported separately because a model can be accurate and still highly biased."],
         tables=[
             (["Metric", "Better", "Meaning"], [
                 ["HR / NDCG / MRR", "higher", "did we predict the next item?"],
                 ["Precision@10", "higher", "fraction of top-10 that is relevant"],
                 ["Coverage / Tail%", "higher", "how much of the catalogue is used?"],
                 ["AvgPop@10", "lower", "how famous the recommended items are"],
                 ["MAE / RMSE", "lower", "error in predicted star rating"],
             ]),
             (["Setting", "Value"], [
                 ["Grid", "4 validation points per deep model"],
                 ["Seeds", "2026 / 2027 / 2028"],
                 ["Bootstrap", "10,000 user resamples"],
                 ["Hardware", "i5-13500HX + RTX 4050 (6 GB)"],
                 ["Software", "RecBole 1.2.1, PyTorch CUDA 12.1"],
             ]),
         ],
         note="Five automated RecBole patches and a torch.load shim make the environment reproducible."),

    dict(title="8. Final Comparison and Accuracy Results",
         subtitle="Accuracy plus beyond-accuracy and cost in one table",
         paras=["SASRec is the strongest model on both HR@10 and NDCG@10. Deep models cost much more training time than classical baselines."],
         table=(["Model", "HR@10", "NDCG@10", "Coverage", "AvgPop", "Train"], [
             ["SASRec", "0.1316", "0.0579", "0.4814", "135.64", "559 s"],
             ["BERT4Rec", "0.1139", "0.0557", "0.3833", "151.00", "556 s"],
             ["LightGCN", "0.1001", "0.0491", "0.0767", "291.65", "97 s"],
             ["ALS", "0.0888", "0.0438", "0.4112", "147.28", "2.81 s"],
             ["UserKNN", "0.0945", "0.0427", "0.2122", "211.54", "0.16 s"],
             ["Hybrid", "0.0892", "0.0410", "0.2232", "188.24", "0.31 s"],
             ["SVD", "0.0892", "0.0404", "0.2764", "174.40", "0.15 s"],
             ["ItemKNN", "0.0743", "0.0359", "0.0968", "262.72", "0.25 s"],
             ["Popularity", "0.0584", "0.0282", "0.0442", "311.99", "0.00 s"],
         ]),
         images=[("acc.png", 90, 42)],
         note="Inference time and parameter counts were not measured; the table reports the actual recorded training time."),

    dict(title="9. Beyond Accuracy and Computational Efficiency",
         subtitle="Accuracy and popularity bias are different axes",
         paras=["SASRec and BERT4Rec combine good accuracy with high coverage. LightGCN is accurate but concentrates on famous movies."],
         table=(["Model", "Coverage@10", "AvgPop@10", "Tail%@10"], [
             ["SASRec", "0.4814", "135.64", "0.0046"],
             ["BERT4Rec", "0.3833", "151.00", "0.0043"],
             ["ALS", "0.4112", "147.28", "0.0000"],
             ["LightGCN", "0.0767", "291.65", "0.0010"],
             ["SVD", "0.2764", "174.40", "0.0000"],
             ["UserKNN", "0.2122", "211.54", "0.0000"],
             ["ItemKNN", "0.0968", "262.72", "0.0000"],
             ["Popularity", "0.0442", "311.99", "0.0000"],
         ]),
         images=[("bey.png", 90, 42)],
         note="Efficiency answer: deep models cost 97-559 s versus under 3 s for ALS and under 1 s for other classical methods."),

    dict(title="10. Our New Contribution — CDR",
         subtitle="Calibrated Debiasing Re-ranking, explained simply",
         paras=[
             "CDR is a post-processing step. It multiplies each item's score by an inverse-propensity factor so popular items are demoted. No retraining is needed.",
             "The strength lambda is chosen on the validation split with a do-no-harm rule: take the largest lambda whose NDCG loss is at most 1%. That lambda is evaluated on test once.",
         ],
         table=(["Operator", "Formula", "Idea"], [
             ["cdr", "s * (p_ref/p)^lambda", "multiplicative, our main method"],
             ["addpen", "s - lambda*log(p)", "additive popularity penalty"],
             ["expo", "s / p^lambda", "exposure-style penalty"],
         ]),
         images=[("pareto.png", 90, 40)],
         note="Analogy: a shop assistant who usually shows only best-sellers is gently asked to show some lesser-known items, as long as the customer still finds what they want."),

    dict(title="11. Debiasing Results and Significance",
         subtitle="Can we improve fairness without hurting accuracy?",
         paras=["With lambda chosen on validation, coverage gains are significant while NDCG changes are not."],
         tables=[
             (["Model / operator", "lambda", "Coverage gain", "p"], [
                 ["SASRec expo", "0.05", "+0.0472", "<0.001"],
                 ["LightGCN cdr", "0.30", "+0.0270", "<0.001"],
                 ["BERT4Rec cdr", "0", "0", "1.0"],
                 ["BERT4Rec addpen", "0.02", "+0.0072", "<0.001"],
             ]),
             (["Comparison", "dHR@10", "p", "Significant?"], [
                 ["SASRec vs BERT4Rec", "+0.0177", "0.032", "yes"],
                 ["SASRec vs LightGCN", "+0.0315", "0.0066", "yes"],
                 ["BERT4Rec vs LightGCN", "+0.0138", "0.226", "no"],
             ]),
         ],
         images=[("seeds.png", 80, 35)],
         note="Three seeds and 10,000-resample paired bootstrap: HR differences are supported, NDCG differences are not."),

    dict(title="12. Working Recommendation Interface and Cold Start",
         subtitle="A demonstrable app and an excellent viva question",
         paras=[
             "recommendation_app.py is a working Streamlit interface. Run it with: streamlit run recommendation_app.py. It was import-tested successfully.",
             "Cold-start users: a new user has little or no history, so sequential models cannot exploit much and popularity is the safe fallback. Cold-start movies: a new movie has no embedding or similarity history, so collaborative filtering struggles; genre metadata would help but is outside this collaborative-only study.",
         ],
         bullets=[
             "UI: select a user and a model (SASRec, BERT4Rec or LightGCN).",
             "Recommended Movies: Toy Story, Star Wars, Fargo, Silence of the Lambs, ...",
             "Model performance cards: HR@10, NDCG@10, Coverage, Average popularity.",
             "The MovieLens setup does not fully solve cold start; the demo is warm-start only.",
             "This converts the project from a paper into a demonstrable software system.",
         ],
         note="Viva answer: for a new user, recommend by popularity until enough history is collected, then switch to the personalised model."),

    dict(title="13. Diversity, ILD and Genre Analysis",
         subtitle="One extra diversity metric is enough",
         paras=[
             "Intra-List Diversity (ILD) measures how different the genres inside one top-10 list are. Genre distribution shows which genres each model repeatedly recommends.",
         ],
         table=(["Model", "ILD", "Top genre"], [
             ["Popularity", "0.6816", "Drama"],
             ["SVD", "0.7089", "Drama"],
             ["SASRec", "0.6338", "Drama"],
             ["BERT4Rec", "0.6651", "Drama"],
             ["LightGCN", "0.7098", "Drama"],
         ]),
         images=[("genres.png", 110, 46)],
         note="Accuracy + Coverage + Popularity + Diversity gives a much more complete recommender-system evaluation."),

    dict(title="14. Reproducibility, Conclusion and Future Work",
         subtitle="What is done and what remains",
         paras=[
             "SASRec is the best model on accuracy and coverage; CDR/expo significantly improves coverage with no significant accuracy loss. Seed variance matters as much as tuning, so single-seed claims are unsafe.",
             "Honest limitations: small and old datasets, three seeds, modest grids, reduced-budget ML-1M runs, and CDR is post-hoc rather than a new learning algorithm.",
         ],
         bullets=[
             "Reproduce: make_report.py builds all tables/charts; private GitHub repo has all scripts.",
             "Done: architecture, objectives, literature gap, UI, cold start, ILD, genre, efficiency, final comparison.",
             "To do: IEEE 10-page formatting, BibTeX with DOI links, anonymised PDF, final cross-check.",
             "Future: learned re-rankers, user-group fairness, larger datasets, full ML-1M runs.",
             "Framing: rigorous empirical study with a do-no-harm debiasing add-on, not a novelty overclaim.",
         ],
         note="Final thought: the main contribution is trustworthiness — one protocol, validation-only tuning, multiple seeds, significance tests and full reproducibility."),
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

        images = pg.get("images")
        if images is None and pg.get("image"):
            images = [(pg["image"], 90, 45)]
        for spec in (images or []):
            name, wmm, hmm = spec
            ip = TMP / name
            if ip.exists():
                c.drawImage(ImageReader(str(ip)), left, y - hmm * mm,
                            width=wmm * mm, height=hmm * mm)
                y -= (hmm + 3) * mm

        for b in pg.get("bullets", []):
            c.setFont("Helvetica", 10.3)
            lines = wrap(b, 102)
            c.drawString(left, y, "• " + lines[0]); y -= 4.8 * mm
            for ln in lines[1:]:
                c.drawString(left + 4 * mm, y, ln); y -= 4.8 * mm

        tables = pg.get("tables")
        if tables is None and pg.get("table"):
            tables = [pg["table"]]
        for headers, rows in (tables or []):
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
        images = pg.get("images")
        if images is None and pg.get("image"):
            images = [(pg["image"], 4.8)]
        for spec in (images or []):
            name, win = spec[0], spec[1]
            ip = TMP / name
            if ip.exists():
                d.add_picture(str(ip), width=Inches(win / 25.4))
        for b in pg.get("bullets", []):
            d.add_paragraph(b, style="List Bullet")
        tables = pg.get("tables")
        if tables is None and pg.get("table"):
            tables = [pg["table"]]
        for headers, rows in (tables or []):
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
