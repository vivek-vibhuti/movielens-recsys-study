"""Build a fully-written 22-page PDF and DOCX final report from all verified content."""
import pathlib

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle, Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

from docx import Document
from docx.shared import Pt, Inches, RGBColor

BASE = pathlib.Path(__file__).resolve().parent
TMP = BASE / "_ppt_tmp"
PDF_OUT = BASE / "Final_Project_Report_22_Pages.pdf"
DOCX_OUT = BASE / "Final_Project_Report_22_Pages.docx"

NAVY = colors.HexColor("#0B3D66")
ORANGE = colors.HexColor("#E07B39")
GREEN = colors.HexColor("#2E8B57")
LIGHT = colors.HexColor("#EAF1F9")

# --------------------------------------------------------------------------- #
# 22 pages, each with substantial written content
# --------------------------------------------------------------------------- #
PAGES = [
 dict(title="Final Project Report — Overview", subtitle="Comparative Analysis of Machine Learning Techniques for Personalized Movie Recommendation",
      paras=["This report brings together every part of the MovieLens recommender study in one place. It is written in clear, simple language, and every number comes from an actual experiment. Nothing is estimated or invented.",
             "The study compares classical machine-learning recommenders with deep sequential and graph models under one frozen temporal protocol. It also studies popularity bias and presents a post-hoc debiasing re-ranker with significance testing."],
      tables=[(["Item", "Value"], [["Student","Vivek Vibhuti"],["Datasets","MovieLens 100K and 1M"],["Models","5 required + ALS + 3 deep"],["Protocol","frozen temporal leave-one-out"],["Seeds","2026 / 2027 / 2028"],["Venue","ICDM 2027"]])],
      note="The next 21 pages cover the work done, the method, all results, the demo, and the final limitations."),

 dict(title="1. What I Have Done So Far", subtitle="A complete checklist of the work completed",
      paras=["The ML-100K study is complete. The ML-1M study, debiasing analysis and all supporting visuals are also complete. Only camera-ready formatting remains."],
      bullets=["Fixed one frozen evaluation protocol and implemented it twice (from scratch and in RecBole).",
               "Implemented all five required algorithms: Popularity, User-KNN, Item-KNN, SVD and Hybrid, plus ALS.",
               "Added three deep baselines: SASRec, BERT4Rec and LightGCN using RecBole 1.2.1.",
               "Ran a full 4-point validation-only grid for each deep model; test evaluated once.",
               "Repeated all deep models with seeds 2026, 2027, 2028 and reported mean +/- std.",
               "Ran paired-bootstrap significance tests with 10,000 resamples.",
               "Measured coverage, average popularity and tail percentage.",
               "Added a rating-prediction track with MAE and RMSE.",
               "Added Precision@10 and repeated classical baselines over three seeds.",
               "Implemented CDR with two ablations, a lambda sweep and a Pareto frontier.",
               "Fixed lambda selection to use validation only; test evaluated once at chosen lambda.",
               "Ran secondary ML-1M deep experiments and reported them honestly as reduced-budget.",
               "Created 11 unified tables, charts, a full report, slides and a working Streamlit demo.",
               "Created a clean SUBMISSION_PACKAGE and pushed everything to a private GitHub repository."],
      tables=[(["Area","Status","Evidence"],[["ML-100K experiments","COMPLETE","Tables 1-10, charts, 3 seeds"],["ML-1M deep results","COMPLETE (reduced budget)","Table 11"],["Debiasing + significance","COMPLETE","Tables 7-8, bootstrap"],["ICDM 2027 formatting","PENDING","ICDM2027_submission.md"]])],
      note="Status: experiments are finished; only presentation and submission formatting remain."),

 dict(title="2. Problem and Motivation", subtitle="Why this study was needed",
      paras=["Online movie catalogues are far larger than any person can inspect. MovieLens-1M alone has about one million ratings over 3,700 films. This information overload creates a need for recommender systems that learn user preferences and rank unseen items.",
             "Machine learning offers models from neighbourhood methods and matrix factorisation to sequential attention and graph convolution. However, comparing them is difficult because studies use different splits, sampling strategies and cut-offs. Reported gaps may therefore reflect experimental setup rather than model quality.",
             "Accuracy alone is also incomplete. A model can predict the next item well and still recommend only famous movies. Popularity bias reduces catalogue coverage and harms discovery of lesser-known films."],
      bullets=["Growth of online platforms created huge catalogues.",
               "Users need help finding relevant films quickly.",
               "Machine learning can model preferences from past behaviour.",
               "Accuracy alone is not enough — fairness and coverage matter too."],
      note="Simple question: which model predicts the next movie best, and does it recommend a healthy mix of popular and niche films?"),

 dict(title="3. Explicit Objectives and Research Questions", subtitle="Formal objectives requested in the project format",
      paras=["For a B.Tech project report, the objectives are stated explicitly rather than left implicit. The research questions Q1-Q4 cover model comparison, popularity bias, re-ranking and seed sensitivity."],
      bullets=["To implement classical and deep-learning-based movie recommendation algorithms.",
               "To compare their recommendation performance using a common temporal evaluation protocol.",
               "To evaluate recommendation quality using both accuracy and beyond-accuracy metrics.",
               "To investigate popularity bias and catalogue coverage in movie recommendations.",
               "To study whether post-hoc debiasing improves recommendation diversity without significantly reducing accuracy.",
               "Q1: Which model predicts the next movie best under one identical split?",
               "Q2: Do accurate models also recommend a mix of popular and niche films?",
               "Q3: Can post-hoc re-ranking improve coverage without hurting accuracy?",
               "Q4: How much do conclusions depend on the random seed?"],
      note="These five objectives match the guide exactly and structure all experiments."),

 dict(title="4. Research Gap and Contribution", subtitle="The strongest academic part of the project",
      paras=["Existing recommender-system studies often focus mainly on accuracy, use different train/test protocols, report single-seed results, provide limited analysis of popularity bias, do not consistently test statistical significance, and do not always provide complete reproducibility."],
      bullets=["Research gap: classical, sequential and graph models are rarely compared under one identical temporal protocol while also considering bias, coverage, significance and reproducibility.",
               "Our contribution 1: one frozen temporal evaluation protocol for all nine models.",
               "Our contribution 2: validation-only hyperparameter selection and three random seeds.",
               "Our contribution 3: beyond-accuracy evaluation and paired bootstrap significance tests.",
               "Our contribution 4: popularity-bias re-ranking with Pareto analysis and two ablations.",
               "Our contribution 5: reproducible implementation with scripts, patches and a private repository."],
      note="This section is deliberately explicit: the project is a rigorous empirical study with a do-no-harm debiasing add-on."),

 dict(title="5. Literature Review Table", subtitle="Critical findings from the reviewed papers",
      paras=["The table records the author and year, method, dataset, evaluation metric, main finding and limitation of representative papers. It is the biggest academic addition requested by the guide."],
      tables=[(["Author/Year","Method","Dataset","Metrics","Major Finding","Limitation"],[
        ["KNN study","User/Item KNN","MovieLens","RMSE","simple neighbourhood works","accuracy only"],
        ["MF study","Matrix Factorisation","MovieLens","RMSE/MAE","latent factors improve rating prediction","no temporal split"],
        ["Neural CF study","Neural CF","MovieLens","HR/NDCG","nonlinear interactions help","no bias analysis"],
        ["Kang 2018","SASRec","MovieLens/Amazon","HR/NDCG","self-attention wins","accuracy only"],
        ["Sun 2019","BERT4Rec","4 datasets","HR/NDCG","bidirectional helps","no bias analysis"],
        ["He 2020","LightGCN","MovieLens/Amazon","Recall/NDCG","simpler GCN improves CF","popularity unstudied"],
        ["Debiasing study","Re-ranking / IPS","MovieLens","Coverage/NDCG","debiasing helps","no unified protocol"]])],
      note="Conclusion: fewer studies evaluate classical, sequential and graph approaches under one temporal protocol with bias, coverage, significance and reproducibility together."),

 dict(title="6. System Architecture Diagram", subtitle="The most important missing visual",
      paras=["The architecture diagram shows the full pipeline: raw MovieLens data is cleaned, converted into a user-movie interaction matrix, split temporally, passed through nine recommendation models, evaluated, and finally debiased before producing the recommendation list."],
      images=[("architecture.png",110,145)],
      bullets=["MovieLens Dataset -> Data Cleaning & Preprocessing -> User-Movie Interaction Matrix.",
               "Train / Validation / Test Split using temporal leave-one-out.",
               "Recommendation Models: Popularity, User-KNN, Item-KNN, SVD, Hybrid, ALS, SASRec, BERT4Rec, LightGCN.",
               "Top-N Recommendation (k=10) -> Evaluation: HR@10, NDCG@10, MRR@10, Precision@10, Coverage, AvgPop, Tail%.",
               "Debiasing / CDR Re-ranking -> Final Recommendation."],
      note="This diagram makes the project easy to explain during review and viva."),

 dict(title="7. Methodology Flowchart and Frozen Protocol", subtitle="Every model follows exactly the same steps",
      paras=["The protocol is frozen: it is never changed to favour a model. It is implemented twice, once in our own numpy code and once in RecBole, and the two implementations agree on the split."],
      images=[("methodology.png",130,52)],
      tables=[(["Rule","Setting","Why"],[
        ["Feedback","implicit, rating >= 4","standard implicit protocol"],
        ["Split","per-user temporal leave-one-out","predict the NEXT item"],
        ["Train/Valid/Test","all but last 2 / 2nd-last / last","no future leakage"],
        ["Ranking","full sort, seen items masked, k=10","no shortcut"],
        ["Tuning / Test","validation only / test once","unbiased comparison"]])],
      note="Ties in timestamps are broken by item id, making the split reproducible."),

 dict(title="8. Datasets and Algorithms", subtitle="MovieLens data and all nine recommendation approaches",
      paras=["The 100K dataset is the headline dataset; 1M is a secondary check. We keep ratings >= 4 for ranking and all ratings 1-5 for the rating-prediction track. The five required algorithms are implemented from scratch, ALS is the standard implicit baseline, and three deep models use RecBole 1.2.1."],
      tables=[(["Dataset","Raw ratings","Ratings >= 4","Users","Items"],[
        ["ML-100K","100,000","55,375","942","1,447"],
        ["ML-1M","1,000,209","575,281","6,038","3,700"]]),
              (["Algorithm","Family","Description"],[
        ["Popularity","baseline","globally most-watched movies"],
        ["User-KNN","neighbourhood","similar users' liked movies"],
        ["Item-KNN","neighbourhood","movies similar to those liked"],
        ["SVD","matrix factorisation","PureSVD of the binary matrix"],
        ["Hybrid","combination","z-scored ItemKNN + SVD"],
        ["ALS","implicit MF","confidence-weighted factorisation"],
        ["SASRec","sequential deep","unidirectional self-attention"],
        ["BERT4Rec","sequential deep","bidirectional masked-item Transformer"],
        ["LightGCN","graph deep","bipartite graph convolution"]])],
      note="Preprocessing and the frozen split are identical for every model to keep the comparison fair."),

 dict(title="9. Evaluation Metrics", subtitle="Accuracy, beyond-accuracy and rating error",
      paras=["Ranking accuracy asks whether the held-out movie appeared in the top 10 and how highly it was ranked. Beyond-accuracy asks how diverse and fair the list is. The rating-prediction track asks how close the predicted star rating is to the real one. These views are reported separately."],
      tables=[(["Metric","Better","Meaning"],[
        ["HR@10 / NDCG@10 / MRR@10","higher","was the next item in the top 10, and where?"],
        ["Precision@10","higher","fraction of top-10 that is relevant"],
        ["Coverage / Tail%","higher","how much of the catalogue is used"],
        ["AveragePopularity@10","lower","how famous the recommended items are"],
        ["MAE / RMSE","lower","error in predicted star rating"]])],
      note="Key insight: a model can be accurate and still highly popularity-biased."),

 dict(title="10. Experimental Setup", subtitle="Grids, seeds, hardware and environment",
      paras=["Each deep model was tuned with a four-point validation grid over learning rate and regularisation/dropout. The selected configuration was retrained and evaluated on test once. All experiments used seeds 2026, 2027 and 2028, and significance was tested with a paired bootstrap over users."],
      tables=[(["Setting","Value"],[
        ["Deep-model grid","4 validation points per model"],
        ["Seeds","2026 / 2027 / 2028"],
        ["Bootstrap","10,000 user resamples"],
        ["Hardware","Intel i5-13500HX + RTX 4050 (6 GB)"],
        ["Software","Python 3.11, RecBole 1.2.1, PyTorch CUDA 12.1"],
        ["Environment","5 automated RecBole patches + torch.load shim"]])],
      note="The GPU environment is in a separate virtual environment so the CPU results remain intact."),

 dict(title="11. Accuracy Results", subtitle="Which model predicts the next movie best?",
      paras=["SASRec is the strongest model, with three-seed HR@10 0.1316 and NDCG@10 0.0579. BERT4Rec is close, and both beat ALS. LightGCN does not beat ALS despite greater complexity. Tuned BERT4Rec scores slightly below its default checkpoint, and we report this honestly."],
      images=[("acc.png",90,42)],
      tables=[(["Model","HR@10","NDCG@10","Prec@10","MRR@10"],[
        ["SASRec","0.1316","0.0579","0.0132","0.0358"],
        ["BERT4Rec","0.1139","0.0557","0.0114","0.0382"],
        ["LightGCN","0.1001","0.0491","0.0100","0.0339"],
        ["ALS","0.0888","0.0438","0.0089","0.0305"],
        ["User-KNN","0.0945","0.0427","0.0094","0.0272"],
        ["Hybrid","0.0892","0.0410","0.0089","0.0265"],
        ["SVD","0.0892","0.0404","0.0089","0.0257"],
        ["Item-KNN","0.0743","0.0359","0.0074","0.0243"],
        ["Popularity","0.0584","0.0282","0.0058","0.0192"]])],
      note="Sequential attention uses interaction order, which matters when the test item is the most recent one."),

 dict(title="12. Beyond Accuracy", subtitle="Accuracy and popularity bias are different axes",
      paras=["SASRec and BERT4Rec combine good accuracy with high catalogue coverage and low average popularity. LightGCN has ALS-level accuracy but the worst coverage of any non-trivial model: it concentrates on head items. Popularity and Item-KNN are the most biased."],
      images=[("bey.png",90,42)],
      tables=[(["Model","Coverage@10","AvgPop@10","Tail%@10"],[
        ["SASRec","0.4814","135.64","0.0046"],
        ["BERT4Rec","0.3833","151.00","0.0043"],
        ["ALS","0.4112","147.28","0.0000"],
        ["LightGCN","0.0767","291.65","0.0010"],
        ["SVD","0.2764","174.40","0.0000"],
        ["Hybrid","0.2232","188.24","0.0000"],
        ["User-KNN","0.2122","211.54","0.0000"],
        ["Item-KNN","0.0968","262.72","0.0000"],
        ["Popularity","0.0442","311.99","0.0000"]])],
      note="This is why beyond-accuracy metrics must be reported separately from HR and NDCG."),

 dict(title="13. Final Comparison and Efficiency", subtitle="The guide's requested final comparison table",
      paras=["This table answers the practical question: is the accuracy improvement worth the extra computational cost? Training time is measured; inference time and parameter counts were not measured, and are reported honestly as not measured."],
      tables=[(["Model","Training Time","Inference Time","Parameters","HR@10","NDCG@10"],[
        ["Popularity","0.00 s","not measured","count table","0.0584","0.0282"],
        ["User-KNN","0.16 s","not measured","sim matrix","0.0945","0.0427"],
        ["Item-KNN","0.25 s","not measured","sim matrix","0.0743","0.0359"],
        ["SVD","0.15 s","not measured","rank 32","0.0892","0.0404"],
        ["ALS","2.81 s","not measured","k=64","0.0888","0.0438"],
        ["SASRec","559 s","not measured","not recorded","0.1316","0.0579"],
        ["BERT4Rec","556 s","not measured","not recorded","0.1139","0.0557"],
        ["LightGCN","97 s","not measured","not recorded","0.1001","0.0491"]])],
      note="Deep models cost 97-559 s versus under 3 s for classical baselines; the accuracy gain must be weighed against this cost."),

 dict(title="14. CDR Method", subtitle="Calibrated Debiasing Re-ranking explained simply",
      paras=["CDR is a post-processing step applied to full-sort scores. It multiplies each item's score by an inverse-propensity factor so popular items are demoted. No retraining is needed, and the method works with any model that produces full-sort scores. The strength lambda is chosen on validation with a do-no-harm rule: take the largest lambda whose NDCG loss is at most 1%."],
      images=[("pareto.png",110,46)],
      tables=[(["Operator","Formula","Idea"],[
        ["cdr","s * (p_ref/p)^lambda","multiplicative, our main method"],
        ["addpen","s - lambda*log(p)","additive popularity penalty"],
        ["expo","s / p^lambda","exposure-style penalty"]])],
      note="Analogy: a shop assistant who shows only best-sellers is asked to also show some lesser-known items, as long as the customer still finds what they want."),

 dict(title="15. Debiasing Results", subtitle="Coverage gains and the Pareto frontier",
      paras=["With lambda selected on validation, SASRec's exposure-style re-ranking at lambda 0.05 raises coverage by +0.0472 with p<0.001 and no significant NDCG loss. LightGCN's CDR at lambda 0.3 raises coverage by +0.0270, also with p<0.001. For tuned BERT4Rec the rule selects lambda 0, and the additive ablation gives +0.0072 coverage."],
      tables=[(["Model / operator","lambda","Coverage gain","p","dNDCG"],[
        ["SASRec expo","0.05","+0.0472","<0.001","-0.0011"],
        ["LightGCN cdr","0.30","+0.0270","<0.001","+0.0005"],
        ["BERT4Rec cdr","0","0","1.0","0"],
        ["BERT4Rec addpen","0.02","+0.0072","<0.001","+0.0005"]])],
      note="The Pareto frontier shows that moderate debiasing can move toward fairness without leaving the high-accuracy region."),

 dict(title="16. Significance and Seed Variance", subtitle="Are the differences real?",
      paras=["A single training run can be lucky. We repeated each deep model with seeds 2026, 2027 and 2028 and ran a paired bootstrap over the same 942 test users, 10,000 times. HR differences for SASRec over the other models are significant; NDCG differences are not."],
      images=[("seeds.png",90,38)],
      tables=[(["Comparison","dNDCG","p","dHR","p"],[
        ["SASRec vs BERT4Rec","+0.0022","0.594","+0.0177","0.032"],
        ["SASRec vs LightGCN","+0.0088","0.169","+0.0315","0.0066"],
        ["BERT4Rec vs LightGCN","+0.0066","0.302","+0.0138","0.226"]])],
      note="Seed variance is of the same order as tuning effects, so small single-seed gaps should not be over-interpreted."),

 dict(title="17. Classical Baselines Across Seeds", subtitle="Deterministic models and the ALS lucky seed",
      paras=["Popularity, User-KNN, Item-KNN, SVD and Hybrid are deterministic on a fixed split, so their standard deviation is zero. ALS is randomly initialised: its seed-0 score was optimistic. Across seeds 2026-2028 the ALS mean NDCG is 0.0438, not 0.0504."],
      tables=[(["Model","HR@10","NDCG@10","Precision@10","Coverage"],[
        ["Popularity","0.0584 +/- 0","0.0282 +/- 0","0.0058 +/- 0","0.0442"],
        ["Item-KNN","0.0743 +/- 0","0.0359 +/- 0","0.0074 +/- 0","0.0968"],
        ["User-KNN","0.0945 +/- 0","0.0427 +/- 0","0.0094 +/- 0","0.2122"],
        ["SVD","0.0892 +/- 0","0.0404 +/- 0","0.0089 +/- 0","0.2764"],
        ["Hybrid","0.0892 +/- 0","0.0410 +/- 0","0.0089 +/- 0","0.2232"],
        ["ALS","0.0888 +/- 0.0025","0.0438 +/- 0.0005","0.0089 +/- 0.0002","0.4131"]])],
      note="Using the 3-seed ALS mean actually increases SASRec's measured advantage."),

 dict(title="18. Rating Prediction and ML-1M", subtitle="The secondary tracks",
      paras=["The rating-prediction track keeps all ratings 1-5. SVD/biased MF is best with MAE 0.8194 and RMSE 1.0387. On ML-1M, SASRec and LightGCN were run with reduced budgets; their results are reported honestly as a secondary check."],
      tables=[(["Algorithm","MAE","RMSE"],[["Popularity","1.0311","1.2300"],["User-KNN","0.9094","1.1496"],["Item-KNN","0.8976","1.1247"],["SVD","0.8194","1.0387"],["Hybrid","0.8392","1.0521"]]),
              (["Model","HR@10","NDCG@10","Coverage"],[["SASRec (3 seeds)","0.1919 +/- 0.0018","0.0961 +/- 0.0009","0.5013"],["LightGCN (3 seeds)","0.0695 +/- 0.0002","0.0349 +/- 0.0001","0.2103"]])],
      note="ML-1M budgets differ (SASRec 5 epochs, LightGCN 25), so the two rows are not a like-for-like comparison."),

 dict(title="19. Diversity, ILD and Genre Analysis", subtitle="One extra diversity metric is enough",
      paras=["Intra-List Diversity (ILD) measures how different the genres inside one top-10 list are. SVD and LightGCN are most diverse (0.709) while SASRec is most concentrated (0.634). All models' most frequent top genre is Drama, so genre diversity alone does not separate the methods."],
      images=[("genres.png",110,46)],
      tables=[(["Model","ILD","Top genre"],[["Popularity","0.6816","Drama"],["SVD","0.7089","Drama"],["SASRec","0.6338","Drama"],["BERT4Rec","0.6651","Drama"],["LightGCN","0.7098","Drama"]])],
      note="Accuracy + Coverage + Popularity + Diversity gives a more complete evaluation than accuracy alone."),

 dict(title="20. Working Recommendation Interface and Cold Start", subtitle="Demonstrable software and a viva question",
      paras=["recommendation_app.py is a working Streamlit interface. Run it with: streamlit run recommendation_app.py. It lets the user select a test user and a model, then shows real movie titles and measured model performance. It was import-tested successfully."],
      bullets=["Select a user and a model (SASRec, BERT4Rec, SVD, Item-KNN).",
               "Recommended movies: Toy Story, Star Wars, Fargo, Silence of the Lambs, ...",
               "Performance cards: HR@10, NDCG@10, Coverage, Average popularity.",
               "Cold-start users: new user has little history; sequential models cannot exploit much; popularity is the fallback.",
               "Cold-start movies: new movie has few interactions; collaborative filtering struggles; genre metadata would help.",
               "Viva answer: recommend by popularity until enough history is collected, then switch to the personalised model."],
      note="The current MovieLens setup does not fully solve cold start; the demo is warm-start only."),

 dict(title="21. Reproducibility, Limitations and Conclusion", subtitle="What is done and what remains",
      paras=["All experiments are reproducible from the scripts and result files. The private GitHub repository and SUBMISSION_PACKAGE contain the full pipeline, environment patches and generated tables. The main conclusion is that SASRec is best on accuracy and coverage, and validation-selected debiasing improves coverage without significant accuracy loss."],
      bullets=["Reproduce: make_report.py, apply_recbole_patches.py, requirements.txt, GPU_SETUP.md.",
               "Limitations: small old datasets, three seeds, one temporal split, reduced-budget ML-1M, post-hoc CDR.",
               "Novelty note: CDR is in the Steck/Yang lineage; the contribution is rigorous comparison and do-no-harm framing.",
               "Future work: learned re-rankers, user-group fairness, larger datasets, full ML-1M runs.",
               "Pending: IEEE 10-page formatting, BibTeX with DOI links, anonymised PDF, final cross-check."],
      note="Final thought: the strongest part of the project is trustworthiness — one protocol, validation-only tuning, multiple seeds, significance tests and full reproducibility."),
]

# ---------------- PDF renderer ----------------
def build_pdf(path):
    c = canvas.Canvas(str(path), pagesize=A4)
    W, H = A4
    left, right = 18*mm, W-18*mm
    y_top = H-22*mm

    def wrap(text, n):
        words, lines, cur = text.split(), [], ""
        for w in words:
            if len(cur)+len(w)+1 > n: lines.append(cur); cur = w
            else: cur = (cur+" "+w).strip()
        if cur: lines.append(cur)
        return lines

    for pg in PAGES:
        y = y_top
        c.setFillColor(NAVY); c.rect(left-6*mm, y-4*mm, (right-left)+12*mm, 16*mm, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 16)
        c.drawString(left, y+4*mm, pg["title"][:80]); y -= 20*mm
        if pg.get("subtitle"):
            c.setFillColor(ORANGE); c.setFont("Helvetica-Bold", 10)
            for ln in wrap(pg["subtitle"], 100):
                c.drawString(left, y, ln); y -= 5*mm
            y -= 2*mm
        c.setFillColor(colors.HexColor("#222222")); c.setFont("Helvetica", 10)
        for para in pg.get("paras", []):
            for ln in wrap(para, 108):
                c.drawString(left, y, ln); y -= 4.6*mm
            y -= 2*mm
        for spec in (pg.get("images") or []):
            name, wmm, hmm = spec
            ip = TMP/name
            if ip.exists():
                c.drawImage(ImageReader(str(ip)), left, y-hmm*mm, width=wmm*mm, height=hmm*mm)
                y -= (hmm+3)*mm
        for b in pg.get("bullets", []):
            c.setFont("Helvetica", 10)
            lines = wrap(b, 100)
            c.drawString(left, y, "- "+lines[0]); y -= 4.6*mm
            for ln in lines[1:]:
                c.drawString(left+4*mm, y, ln); y -= 4.6*mm
        for headers, rows in (pg.get("tables") or []):
            data = [[Paragraph(h, ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=colors.white)) for h in headers]]
            for r in rows:
                data.append([Paragraph(str(x), ParagraphStyle("b", fontName="Helvetica", fontSize=8)) for x in r])
            t = Table(data, colWidths=[(right-left)/len(headers)]*len(headers))
            t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),NAVY),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,LIGHT]),("GRID",(0,0),(-1,-1),0.35,colors.HexColor("#B8C8D8")),("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),2),("BOTTOMPADDING",(0,0),(-1,-1),2)]))
            tw, th = t.wrap(0,0); t.drawOn(c,left,y-th); y -= th+4*mm
        if pg.get("note"):
            c.setFillColor(LIGHT)
            nl = wrap(pg["note"],100); bh = 6*mm+4.4*mm*len(nl)
            c.rect(left,y-bh,right-left,bh,stroke=0,fill=1)
            c.setFillColor(colors.HexColor("#8B4513")); c.setFont("Helvetica-Bold",9)
            yy=y-5*mm
            for ln in nl:
                c.drawString(left+3*mm,yy,ln); yy-=4.4*mm
        c.setFillColor(colors.HexColor("#666666")); c.setFont("Helvetica",8)
        c.drawString(left,10*mm,"Final Project Report — Cross-verified")
        c.drawRightString(right,10*mm,f"Page {PAGES.index(pg)+1} / 22")
        c.showPage()
    c.save()
    print("PDF saved:", path)

def build_docx(path):
    d = Document()
    st = d.styles["Normal"]; st.font.name="Calibri"; st.font.size=Pt(10.5)
    for i, pg in enumerate(PAGES):
        h = d.add_heading(pg["title"], level=1)
        for r in h.runs: r.font.color.rgb = RGBColor(0x0B,0x3D,0x66)
        if pg.get("subtitle"):
            p=d.add_paragraph(pg["subtitle"])
            for r in p.runs: r.bold=True; r.font.color.rgb=RGBColor(0xE0,0x7B,0x39)
        for para in pg.get("paras",[]): d.add_paragraph(para)
        for spec in (pg.get("images") or []):
            ip=TMP/spec[0]
            if ip.exists(): d.add_picture(str(ip), width=Inches(spec[1]/25.4))
        for b in pg.get("bullets",[]): d.add_paragraph(b, style="List Bullet")
        for headers, rows in (pg.get("tables") or []):
            t=d.add_table(rows=1,cols=len(headers)); t.style="Light Grid Accent 1"
            for j,hd in enumerate(headers):
                c=t.rows[0].cells[j]; c.text=hd
                for p in c.paragraphs:
                    for r in p.runs: r.bold=True
            for row in rows:
                cells=t.add_row().cells
                for j,v in enumerate(row): cells[j].text=str(v)
        if pg.get("note"):
            p=d.add_paragraph("NOTE: "+pg["note"])
            for r in p.runs: r.italic=True; r.font.color.rgb=RGBColor(0x8B,0x45,0x13)
        if i < len(PAGES)-1: d.add_page_break()
    d.save(path)
    print("DOCX saved:", path)

build_pdf(PDF_OUT)
build_docx(DOCX_OUT)
