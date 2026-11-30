# How to write the IEEE paper in your own words

The file `ieee_paper.tex` is a complete two-column IEEEtran paper with:
- the exact project title,
- an abstract you can rewrite,
- every section laid out,
- **all numbers already filled in** in the tables,
- 4 figures (accuracy, beyond-accuracy, Pareto, flowchart, architecture),
- 11 verified IEEE-style references,
- `TODO (in your own words)` prompts where you should write your own text.

## Compile
1. Go to Overleaf, create a new project, upload `ieee_paper.tex` and the `figures/` folder.
2. Compile with **pdfLaTeX**. IEEEtran is preinstalled.
3. Keep the author anonymous for double-blind review. Fill your name only for camera-ready.

## What to write yourself (section by section)

| Section | What to write in your own words | Data to use |
|---|---|---|
| Abstract | Problem, method, 2-3 headline results, contribution | SASRec HR 0.1316 / NDCG 0.0579; CDR coverage +0.0472 |
| Introduction | Information overload, role of ML, contributions list | bullets already in the file |
| Related Work | Summarise the 7 papers around Table 1 | `tab:lit`, citations |
| Methodology | Explain the frozen protocol and CDR formula in your words | eq. (1), `fig:method`, `fig:arch` |
| Experimental Setup | Hardware, grids, seeds, bootstrap, patches | `tab:data` |
| Accuracy results | Why SASRec wins, honest BERT4Rec note | `tab:acc`, `fig:acc` |
| Beyond accuracy | Accuracy vs bias, LightGCN's concentration | `tab:bey`, `fig:bey` |
| Debiasing | Coverage gains, lambda from validation, significance | `tab:cdr`, `fig:pareto`, `tab:sig` |
| MAE/RMSE and diversity | Rating-prediction track, ILD, genre | `tab:mae`, `tab:ild` |
| Discussion | Why models differ, cold start, cost vs gain | all tables |
| Conclusion | Best model, debiasing, limitations, future work | your own summary |

## Page limit
ICDM allows 10 pages. The file contains more tables than will comfortably fit.
Keep the core tables (`tab:data`, `tab:acc`, `tab:bey`, `tab:cdr`, `tab:sig`)
and move `tab:mae`, `tab:ild` and some figures to supplementary material if needed.

## Honest framing
Do **not** claim CDR is a completely new algorithm. It is a post-hoc
inverse-propensity re-ranker in the lineage of Steck (2018) and Yang et al.
(2018). The contribution is the frozen protocol, validation-only selection,
do-no-harm rule, Pareto frontier, significance testing and reproducibility.
