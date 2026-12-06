"""
Generate the IEEE-format paper as BOTH:
  - Word (.docx) with exact US Letter / 0.75in margins / two columns / 0.25in gutter
  - PDF with the same two-column layout and IEEE font sizes
Content: real project tables/figures + TODO prompts to write in your own words.
"""
import pathlib

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Table, TableStyle, Image, NextPageTemplate,
                                PageBreak, Flowable)
from reportlab.pdfbase import pdfmetrics

BASE = pathlib.Path(__file__).resolve().parent
FIG = BASE / "IEEE_Paper" / "figures"
DOCX_OUT = BASE / "IEEE_Format_Paper.docx"
PDF_OUT = BASE / "IEEE_Format_Paper.pdf"

TITLE = ("Comparative Analysis of Machine Learning Techniques for "
         "Personalized Movie Recommendation")
AUTHOR = "Anonymous Author(s)"
AFFIL = "[Your Department, Your University, your.email@example.com]"

COL_W = (8.5 - 1.5 - 0.25) / 2  # 3.375 in
GUTTER = 0.25
MARGIN = 0.75
TOP_FRAME_H = 2.15  # inches from top margin down to start of columns

REFERENCES = [
    "Y. Hu, Y. Koren, and C. Volinsky, Collaborative filtering for implicit feedback datasets, in Proc. IEEE ICDM, 2008, pp. 263-272.",
    "P. Cremonesi, Y. Koren, and R. Turrin, Performance of recommender algorithms on top-N recommendation tasks, in Proc. ACM RecSys, 2010, pp. 39-46.",
    "W.-C. Kang and J. McAuley, Self-attentive sequential recommendation, in Proc. IEEE ICDM, 2018, pp. 197-206.",
    "F. Sun et al., BERT4Rec: Sequential recommendation with bidirectional encoder representations from Transformer, in Proc. ACM CIKM, 2019, pp. 1441-1450.",
    "X. He et al., LightGCN: Simplifying and powering graph convolution network for recommendation, in Proc. ACM SIGIR, 2020, pp. 639-648.",
    "W. X. Zhao et al., RecBole: Towards a unified, comprehensive and efficient framework for recommendation algorithms, in Proc. ACM CIKM, 2021, pp. 4653-4664.",
    "L. Xu et al., Towards a more user-friendly and easy-to-use benchmark library for recommender systems (RecBole 1.2.1), in Proc. ACM SIGIR, 2023, pp. 2837-2847.",
    "H. Steck, Calibrated recommendations, in Proc. ACM RecSys, 2018, pp. 154-162.",
    "L. Yang et al., Unbiased offline recommender evaluation for missing-not-at-random implicit feedback, in Proc. ACM RecSys, 2018, pp. 279-287.",
    "H. Abdollahpouri, M. Mansoury, R. Burke, and B. Mobasher, The connection between popularity bias, calibration, and fairness in recommendation, in Proc. ACM RecSys, 2020, pp. 726-731.",
    "T. Schnabel et al., Recommendations as treatments: Debiasing learning and evaluation, in Proc. ICML, 2016.",
]

# Shared content blocks: (kind, payload)
CONTENT = [
    ("h1", "I. INTRODUCTION"),
    ("p", "Online catalogues have grown far beyond what a single user can inspect. MovieLens-1M alone contains approximately one million ratings over 3,700 films, and commercial platforms are orders of magnitude larger. This information overload makes it difficult for users to discover items they will enjoy, and it motivates recommender systems that learn preferences from past behaviour and rank unseen items. Machine learning supplies the underlying models, ranging from neighbourhood methods and matrix factorisation to deep sequential and graph-based architectures."),
    ("p", "Classical collaborative filtering remains a strong reference point. Hu et al. [1] formalised confidence-weighted alternating least squares for implicit feedback, and Cremonesi et al. [2] showed that a truncated singular value decomposition of the binary user-item matrix (PureSVD) is a competitive top-N baseline. Neighbourhood methods such as User-KNN and Item-KNN, and their score-level hybrids, are widely used because they are simple and interpretable. More recently, self-attention has been applied to sequential recommendation: SASRec [3] uses a unidirectional Transformer over recent interactions, while BERT4Rec [4] adopts a bidirectional masked-item objective. Graph-based approaches such as LightGCN [5] simplify graph convolution to neighbourhood aggregation on the user-item bipartite graph. RecBole [6], [7] provides standardised implementations and evaluation protocols for these models."),
    ("p", "Despite this progress, comparing recommender algorithms remains difficult. Studies often evaluate models under different train/test splits, sampling strategies and cut-offs, so reported differences may reflect experimental setup rather than model quality. Accuracy metrics such as hit rate and NDCG also ignore whether a system concentrates on a small set of popular items. Steck [8] showed that post-processing can align recommendation lists with user interests, while Yang et al. [9] and Schnabel et al. [11] used inverse propensity weights to reduce bias in evaluation and learning. Abdollahpouri et al. [10] further connected popularity bias, calibration and user-group fairness. Yet fewer studies evaluate classical, sequential and graph-based models under one identical temporal protocol while simultaneously considering popularity bias, catalogue coverage, statistical significance and reproducibility. Moreover, single-seed results are common even though training randomness can be comparable to the gaps between hyperparameter settings."),
    ("p", "This paper addresses these issues with a reproducible comparison of nine recommenders on MovieLens-100K and a secondary MovieLens-1M study. The main contributions are as follows: (1) one frozen temporal leave-one-out protocol shared by all models, with validation-only tuning and a single test evaluation; (2) five required algorithms (Popularity, User-KNN, Item-KNN, SVD and Hybrid), implicit ALS, and three deep models (SASRec, BERT4Rec and LightGCN); (3) accuracy together with coverage, average popularity and tail percentage, plus a rating-prediction track with MAE and RMSE; (4) three seeds and a paired bootstrap over users to test whether differences are statistically supported; and (5) a post-hoc Calibrated Debiasing Re-ranking (CDR) operator whose strength is selected by a do-no-harm rule on validation, with an accuracy/bias Pareto frontier and two ablations."),
    ("p", "The remainder of this paper is organised as follows. Section II reviews related work and states the research gap. Section III describes the protocol, models and debiasing method. Section IV presents the experimental setup. Section V reports accuracy, beyond-accuracy, significance and debiasing results. Section VI discusses the findings and limitations, and Section VII concludes the paper."),
    ("h1", "II. RELATED WORK"),
    ("p", "Implicit matrix factorisation was formalised by Hu et al. [1], and PureSVD was shown to be a strong top-N baseline by Cremonesi et al. [2]. Sequential recommendation moved from Markov chains to self-attention with SASRec [3]; BERT4Rec [4] added bidirectional masked modelling. LightGCN [5] removed unnecessary graph operations and kept neighbourhood aggregation. Standardised implementations are provided by RecBole [6], [7]. Debiasing has been studied through calibrated recommendations [8], inverse-propensity evaluation [9], Recommendations as Treatments [11], and the link between popularity bias, calibration and fairness [10]. The research gap is clear: most studies focus on accuracy, use different protocols, report single seeds, and rarely test significance or beyond-accuracy bias together."),
    ("table", ("TABLE I  CRITICAL FINDINGS FROM LITERATURE",
               ["Author/Year", "Method", "Finding", "Limitation"],
               [["Hu 2008", "ALS", "confidence weighting helps", "accuracy only"],
                ["Cremonesi 2010", "PureSVD", "strong baseline", "no temporal split"],
                ["Kang 2018", "SASRec", "self-attention wins", "accuracy only"],
                ["Sun 2019", "BERT4Rec", "bidirectional helps", "no bias analysis"],
                ["He 2020", "LightGCN", "simpler GCN improves CF", "popularity unstudied"],
                ["Steck 2018", "Calibration", "post-processing works", "genre calibration"]])),
    ("p", "Research gap: prior studies focus on accuracy, use different splits, report single seeds, and rarely test significance or beyond-accuracy bias."),
    ("h1", "III. METHODOLOGY"),
    ("h2", "A. Frozen Protocol"),
    ("p", "For each user, interactions are sorted by time: the most recent item is test, the second-most-recent is validation, and the rest is training. Ties are broken by item id. Full-sort ranking masks seen items; k = 10. Hyperparameters and the debiasing strength are chosen on validation only; test is evaluated once."),
    ("figure", ("methodology.png", "Fig. 1. Methodology: preprocessing, split, validation-only tuning, test-once evaluation and debiasing.")),
    ("h2", "B. Models and Metrics"),
    ("p", "We compare Popularity, User-KNN, Item-KNN, SVD, Hybrid, ALS, SASRec, BERT4Rec and LightGCN. Accuracy uses HR@10, NDCG@10, MRR@10 and Precision@10; beyond accuracy uses coverage, average popularity and tail percentage. A separate track reports MAE and RMSE."),
    ("h2", "C. Calibrated Debiasing Re-ranking"),
    ("equation", ("s'_ui = s_ui * (p_ref / p_i)^lambda", 1)),
    ("p", "Lambda = 0 recovers the base model; larger lambda demotes popular items more strongly. We choose the largest lambda whose NDCG@10 loss on validation is at most 1%, then evaluate that lambda on test once. Ablations are additive (s - lambda log p) and exposure-style (s / p^lambda). The method needs no retraining and applies to any model producing full-sort scores."),
    ("figure", ("architecture.png", "Fig. 2. System architecture from raw MovieLens data to final debiased recommendations.")),
    ("h1", "IV. EXPERIMENTAL SETUP"),
    ("p", "For ranking we keep ratings >= 4; for rating prediction we keep all ratings 1-5. Hardware was an Intel i5-13500HX with an RTX 4050 (6 GB). Deep models used a four-point validation grid over learning rate and regularisation/dropout; each selected configuration was retrained and evaluated on test once. Seeds were 2026, 2027 and 2028. Significance used a paired bootstrap with 10,000 user resamples. RecBole 1.2.1 required five compatibility patches, applied automatically by our scripts."),
    ("table", ("TABLE II  DATASETS",
               ["Dataset", "Raw", "Rating >= 4", "Users", "Items"],
               [["ML-100K", "100,000", "55,375", "942", "1,447"],
                ["ML-1M", "1,000,209", "575,281", "6,038", "3,700"]])),
    ("h1", "V. RESULTS"),
    ("h2", "A. Accuracy"),
    ("table", ("TABLE III  ACCURACY ON ML-100K (DEEP MODELS: THREE-SEED MEANS)",
               ["Model", "HR@10", "NDCG@10", "Prec@10"],
               [["SASRec", "0.1316", "0.0579", "0.0132"],
                ["BERT4Rec", "0.1139", "0.0557", "0.0114"],
                ["LightGCN", "0.1001", "0.0491", "0.0100"],
                ["ALS", "0.0888", "0.0438", "0.0089"],
                ["User-KNN", "0.0945", "0.0427", "0.0094"],
                ["Hybrid", "0.0892", "0.0410", "0.0089"],
                ["SVD", "0.0892", "0.0404", "0.0089"],
                ["Item-KNN", "0.0743", "0.0359", "0.0074"],
                ["Popularity", "0.0584", "0.0282", "0.0058"]])),
    ("figure", ("acc.png", "Fig. 3. Accuracy comparison on ML-100K.")),
    ("p", "SASRec is the strongest model, with three-seed HR@10 0.1316 and NDCG@10 0.0579. BERT4Rec is close, and both beat ALS. LightGCN does not beat ALS despite greater complexity. Tuned BERT4Rec scores slightly below its default best checkpoint; we keep the protocol-selected value rather than silently replacing it with the better one."),
    ("h2", "B. Beyond Accuracy"),
    ("table", ("TABLE IV  BEYOND ACCURACY ON ML-100K",
               ["Model", "Coverage", "AvgPop", "Tail%"],
               [["SASRec", "0.4814", "135.64", "0.0046"],
                ["BERT4Rec", "0.3833", "151.00", "0.0043"],
                ["ALS", "0.4112", "147.28", "0.0000"],
                ["LightGCN", "0.0767", "291.65", "0.0010"],
                ["SVD", "0.2764", "174.40", "0.0000"],
                ["User-KNN", "0.2122", "211.54", "0.0000"],
                ["Popularity", "0.0442", "311.99", "0.0000"]])),
    ("figure", ("bey.png", "Fig. 4. Coverage versus average popularity.")),
    ("p", "Accuracy and bias are different axes. SASRec and BERT4Rec combine good accuracy with high coverage and low average popularity. LightGCN has ALS-level accuracy but only 0.0767 coverage and average popularity 291.65: it concentrates on head items. Popularity and Item-KNN are the most biased, as expected."),
    ("h2", "C. Debiasing and Significance"),
    ("table", ("TABLE V  CDR RESULTS (LAMBDA FROM VALIDATION)",
               ["Model/op", "lambda", "dCov", "p", "dNDCG"],
               [["SASRec expo", "0.05", "+0.0472", "<0.001", "-0.0011"],
                ["LightGCN cdr", "0.30", "+0.0270", "<0.001", "+0.0005"],
                ["BERT4Rec cdr", "0.00", "0.0000", "1.000", "0.0000"],
                ["BERT4Rec addpen", "0.02", "+0.0072", "<0.001", "+0.0005"]])),
    ("figure", ("pareto.png", "Fig. 5. Accuracy versus popularity-bias frontier.")),
    ("table", ("TABLE VI  PAIRED BOOTSTRAP (10,000 RESAMPLES)",
               ["Comparison", "dNDCG", "p", "dHR", "p"],
               [["SASRec vs BERT4Rec", "+0.0022", "0.594", "+0.0177", "0.032"],
                ["SASRec vs LightGCN", "+0.0088", "0.169", "+0.0315", "0.0066"],
                ["BERT4Rec vs LightGCN", "+0.0066", "0.302", "+0.0138", "0.226"]])),
    ("h2", "D. Rating Prediction and Diversity"),
    ("table", ("TABLE VII  MAE / RMSE (ALL RATINGS 1-5)",
               ["Algorithm", "MAE", "RMSE"],
               [["Popularity", "1.0311", "1.2300"],
                ["User-KNN", "0.9094", "1.1496"],
                ["Item-KNN", "0.8976", "1.1247"],
                ["SVD", "0.8194", "1.0387"],
                ["Hybrid", "0.8392", "1.0521"]])),
    ("h1", "VI. DISCUSSION"),
    ("p", "Sequential attention models beat classical baselines because they use the order of recent interactions, whereas ALS and SVD treat interactions as an unordered matrix. However, their NDCG advantage is not statistically significant against BERT4Rec; the clearest differences are on HR and beyond-accuracy metrics, and they cost 200-600 times more training time than classical baselines. LightGCN is accurate but highly biased: graph propagation lets head items accumulate influence, yielding only 0.0767 coverage. Debiasing is therefore most useful for LightGCN. For the weaker tuned BERT4Rec the do-no-harm rule selects lambda = 0, showing that debiasing cannot rescue a model whose accuracy budget is tight. Cold start remains a limitation: a new user has little history for sequential models, and a new movie has no embedding for collaborative filtering; content metadata would help but is outside this collaborative-only study."),
    ("h1", "VII. CONCLUSION"),
    ("p", "We compared nine recommenders under one frozen temporal protocol with validation-only tuning, three seeds and paired bootstrap tests. SASRec was best on accuracy and beyond accuracy. A post-hoc debiasing re-ranker with a validation do-no-harm rule significantly improved coverage without significant accuracy loss. Future work includes learned re-ranking baselines, user-group fairness, larger datasets and full ML-1M runs. All code and results are archived for reproducibility."),
    ("refs", None),
]

# --------------------------------------------------------------------------- #
# WORD
# --------------------------------------------------------------------------- #
def set_run(run, size, bold=False, italic=False, name="Times New Roman",
            color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.append(rf)
    rf.set(qn('w:eastAsia'), name)
    rf.set(qn('w:ascii'), name)
    rf.set(qn('w:hAnsi'), name)


def add_para(doc, text, size=10, bold=False, italic=False, align=None,
             indent=0.17, color=None, space_after=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(0); pf.space_after = Pt(space_after)
    pf.first_line_indent = Inches(indent)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    set_run(r, size, bold, italic, color=color)
    return p


def set_columns(doc):
    sect = doc.sections[0]
    sectPr = sect._sectPr
    cols = sectPr.find(qn('w:cols'))
    if cols is None:
        cols = OxmlElement('w:cols'); sectPr.append(cols)
    cols.set(qn('w:num'), '2')
    cols.set(qn('w:space'), str(int(GUTTER * 1440)))
    cols.set(qn('w:equalWidth'), '1')


def word_table(doc, caption, headers, rows):
    add_para(doc, caption, size=9, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
             indent=0, space_after=2)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ''
        r = c.paragraphs[0].add_run(h)
        set_run(r, 7.5, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            r = cells[i].paragraphs[0].add_run(str(v))
            set_run(r, 7.5)
    for row in t.rows:
        for c in row.cells:
            c.width = Inches(COL_W / len(headers))
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def build_word():
    doc = Document()
    s = doc.sections[0]
    s.page_width = Inches(8.5); s.page_height = Inches(11)
    s.top_margin = Inches(MARGIN); s.bottom_margin = Inches(MARGIN)
    s.left_margin = Inches(MARGIN); s.right_margin = Inches(MARGIN)
    set_columns(doc)
    st = doc.styles['Normal']
    st.font.name = 'Times New Roman'; st.font.size = Pt(10)
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    st.paragraph_format.space_after = Pt(0)

    add_para(doc, TITLE, size=24, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=8)
    add_para(doc, AUTHOR, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=2)
    add_para(doc, AFFIL, size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=6)
    add_para(doc, "Abstract--Online movie catalogues are too large for users to explore manually, so recommender systems are needed to rank films a user is likely to enjoy. This paper compares classical and deep recommendation algorithms under one frozen temporal evaluation protocol on the MovieLens datasets. Five required algorithms (Popularity, User-KNN, Item-KNN, SVD and Hybrid), implicit ALS, and three deep models (SASRec, BERT4Rec and LightGCN) are evaluated. Hyperparameters are selected on validation only and the test split is evaluated once. Three random seeds and paired bootstrap tests are used to check whether differences are real. SASRec is the most accurate model and also achieves high catalogue coverage, while LightGCN is accurate but concentrates on popular items. A post-hoc inverse-propensity re-ranker with a do-no-harm strength rule significantly improves coverage without a significant loss in accuracy. All code, patches and results are publicly archived for reproducibility.",
             size=9, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0, space_after=3)
    add_para(doc, "Index Terms--recommender systems, collaborative filtering, deep learning, popularity bias, debiasing, reproducibility",
             size=9, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0, space_after=6)

    n_fig = 0
    for kind, payload in CONTENT:
        if kind == 'h1':
            add_para(doc, payload, size=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=4)
        elif kind == 'h2':
            add_para(doc, payload, size=10, italic=True, indent=0, space_after=3)
        elif kind == 'p':
            add_para(doc, payload, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        elif kind == 'equation':
            eq, num = payload
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.space_after = Pt(3)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(eq + "\t\t(" + str(num) + ")")
            set_run(r, 10)
        elif kind == 'table':
            word_table(doc, *payload)
        elif kind == 'figure':
            name, caption = payload
            n_fig += 1
            path = FIG / name
            if path.exists():
                p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.first_line_indent = Inches(0)
                p.add_run().add_picture(str(path), width=Inches(COL_W))
            add_para(doc, caption, size=9, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=4)
        elif kind == 'refs':
            add_para(doc, "REFERENCES", size=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=3)
            for i, ref in enumerate(REFERENCES, 1):
                p = doc.add_paragraph()
                pf = p.paragraph_format
                pf.left_indent = Inches(0.25); pf.first_line_indent = Inches(-0.25)
                pf.line_spacing_rule = WD_LINE_SPACING.SINGLE; pf.space_after = Pt(1)
                r = p.add_run(f"[{i}] {ref}")
                set_run(r, 8)
    doc.save(DOCX_OUT)
    print("Word saved:", DOCX_OUT)


# --------------------------------------------------------------------------- #
# PDF — two frames, title block drawn manually on page 1
# --------------------------------------------------------------------------- #
BODY = ParagraphStyle('body', fontName='Times-Roman', fontSize=10, leading=12,
                      firstLineIndent=10, alignment=4, spaceAfter=0)
H1 = ParagraphStyle('h1', fontName='Times-Bold', fontSize=10, leading=12,
                    alignment=1, spaceBefore=6, spaceAfter=3)
H2 = ParagraphStyle('h2', fontName='Times-Italic', fontSize=10, leading=12,
                    alignment=0, spaceBefore=4, spaceAfter=2)
CAP = ParagraphStyle('cap', fontName='Times-Bold', fontSize=9, leading=11,
                     alignment=1, spaceBefore=3, spaceAfter=3)
REF = ParagraphStyle('ref', fontName='Times-Roman', fontSize=8, leading=9.5,
                     leftIndent=18, firstLineIndent=-18, spaceAfter=1)
EQN = ParagraphStyle('eqn', fontName='Times-Italic', fontSize=10, alignment=1)


def pdf_table(caption, headers, rows):
    data = [[Paragraph(h, ParagraphStyle('th', fontName='Times-Bold', fontSize=7.5,
                                         alignment=1)) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(v), ParagraphStyle('td', fontName='Times-Roman',
                                                      fontSize=7.5, leading=8.5)) for v in row])
    t = Table(data, colWidths=[COL_W * inch / len(headers)] * len(headers))
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E8E8E8')),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    return [Paragraph(caption, CAP), t, Spacer(1, 5)]


def pdf_image(name, caption):
    path = FIG / name
    if not path.exists():
        return []
    from PIL import Image as PILImage
    im = PILImage.open(path)
    w = COL_W * inch
    h = w * im.height / im.width
    return [Image(str(path), width=w, height=h), Paragraph(caption, CAP), Spacer(1, 4)]


def first_page(canv, doc):
    canv.saveState()
    canv.setFont('Times-Bold', 24)
    # title centred across two lines
    canv.drawCentredString(letter[0] / 2, letter[1] - 0.75 * inch - 0.35 * inch,
                           "Comparative Analysis of Machine Learning Techniques")
    canv.drawCentredString(letter[0] / 2, letter[1] - 0.75 * inch - 0.75 * inch,
                           "for Personalized Movie Recommendation")
    canv.setFont('Times-Roman', 11)
    canv.drawCentredString(letter[0] / 2, letter[1] - 0.75 * inch - 1.15 * inch, AUTHOR)
    canv.setFont('Times-Italic', 9)
    canv.drawCentredString(letter[0] / 2, letter[1] - 0.75 * inch - 1.4 * inch, AFFIL)
    canv.setFont('Times-Bold', 9)
    canv.drawString(0.75 * inch, letter[1] - 0.75 * inch - 1.75 * inch, "Abstract--")
    canv.setFont('Times-Roman', 9)
    txt = ("Online catalogues are too large to inspect, so recommender systems rank films a user may enjoy. "
           "This paper compares five required algorithms, ALS and three deep models under one frozen "
           "temporal protocol on MovieLens, with validation-only tuning and a single test evaluation. "
           "Three seeds and paired bootstrap tests check whether differences are real. SASRec is most "
           "accurate and covers 0.4814 of the catalogue; LightGCN is accurate but biased. A post-hoc "
           "debiaser with a validation do-no-harm rule significantly improves coverage without "
           "significant accuracy loss.")
    # simple wrap to page width
    words, line, y = txt.split(), "", letter[1] - 0.75 * inch - 1.92 * inch
    for w in words:
        if len(line) + len(w) > 105:
            canv.drawString(0.75 * inch, y, line); y -= 10.5; line = w
        else:
            line = (line + " " + w).strip()
    if line:
        canv.drawString(0.75 * inch, y, line)
    canv.setFont('Times-Bold', 9)
    canv.drawString(0.75 * inch, y - 20, "Index Terms--")
    canv.setFont('Times-Roman', 9)
    canv.drawString(1.85 * inch, y - 20,
                    "recommender systems, collaborative filtering, deep learning, popularity bias, debiasing.")
    canv.restoreState()


def later_page(canv, doc):
    pass


def build_pdf():
    doc = BaseDocTemplate(str(PDF_OUT), pagesize=letter,
                          leftMargin=MARGIN*inch, rightMargin=MARGIN*inch,
                          topMargin=MARGIN*inch, bottomMargin=MARGIN*inch,
                          title=TITLE, author=AUTHOR)
    # first page: title block + two shorter columns below it
    first_h = letter[1] - MARGIN*inch - (letter[1] - MARGIN*inch - TOP_FRAME_H*inch)
    top = letter[1] - MARGIN*inch - 2.05 * inch
    bottom = MARGIN * inch
    col_h_first = top - bottom
    f1 = Frame(MARGIN*inch, bottom, COL_W*inch, col_h_first, id='L1')
    f2 = Frame((MARGIN + COL_W + GUTTER)*inch, bottom, COL_W*inch, col_h_first, id='R1')
    p1 = PageTemplate(id='first', frames=[f1, f2], onPage=first_page)
    f3 = Frame(MARGIN*inch, bottom, COL_W*inch, letter[1]-2*MARGIN*inch, id='L2')
    f4 = Frame((MARGIN + COL_W + GUTTER)*inch, bottom, COL_W*inch,
               letter[1]-2*MARGIN*inch, id='R2')
    p2 = PageTemplate(id='later', frames=[f3, f4], onPage=later_page)
    doc.addPageTemplates([p1, p2])

    story = [NextPageTemplate('later')]
    for kind, payload in CONTENT:
        if kind == 'h1':
            story.append(Paragraph(payload, H1))
        elif kind == 'h2':
            story.append(Paragraph(payload, H2))
        elif kind == 'p':
            story.append(Paragraph(payload.replace('<', '&lt;'), BODY))
        elif kind == 'equation':
            eq, num = payload
            story.append(Paragraph(f"{eq}    ({num})", EQN))
            story.append(Spacer(1, 4))
        elif kind == 'table':
            story.extend(pdf_table(*payload))
        elif kind == 'figure':
            story.extend(pdf_image(*payload))
        elif kind == 'refs':
            story.append(Paragraph("REFERENCES", H1))
            for i, ref in enumerate(REFERENCES, 1):
                story.append(Paragraph(f"[{i}] {ref}", REF))
    doc.build(story)
    print("PDF saved:", PDF_OUT)


build_word()
build_pdf()
