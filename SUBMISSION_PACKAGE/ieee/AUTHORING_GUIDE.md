# How to write the IEEE paper in your own words

The file `ieee_paper.tex` is a complete two-column IEEEtran paper with:
- the exact project title and anonymous author block,
- a written abstract and **fully written prose in every section**,
- **all numbers already filled in** in the tables,
- 3 figures (methodology, accuracy, beyond-accuracy, Pareto is a 4th),
- 6 tables plus 11 verified IEEE-style references,
- only one `TODO` left: the camera-ready author details.

The source was designed for **4 pages**. Verify on Overleaf; if it exceeds 4
pages, move `tab:mae` and the Pareto figure to supplementary material rather
than shrinking the font below IEEE limits.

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

## IEEE format: sizes and length

Our file uses `\documentclass[conference,twocolumn,10pt]{IEEEtran}`.
**Do not set font sizes manually** — IEEEtran applies them automatically:

| Element | Size / format |
|---|---|
| Paper | US Letter, two columns (~3.5 in each), 12 pt gutter |
| Body text | 10 pt Times, 12 pt line spacing (~56 lines per column) |
| Title | 24 pt, centred, bold |
| Author names / affiliation | 11 pt / 10 pt, centred |
| Abstract and Index Terms | 9 pt, bold run-in heading |
| Section headings | 10 pt small caps, Roman numbering (I, II, ...) |
| Subsection headings | italic, lettered (A, B, ...) |
| Figure and table captions | 8 pt (figures below, tables above) |
| References | 8 pt, numbered `[1]`, `[2]`, ... |
| Citations | square brackets, e.g. `\cite{he2020}` |

**Length:** ICDM 2027 allows **10 pages including references**. Aim for about
6--8 pages of content plus 1 page of references. The abstract should be
**150--200 words** (our draft is about 170). Roughly 5,000--7,000 words total
is typical for a 10-page IEEE conference paper.

Our skeleton has 9 tables and 5 figures — too many for 10 pages. Keep the core
tables (`tab:data`, `tab:acc`, `tab:bey`, `tab:cdr`, `tab:sig`) and move
`tab:mae`, `tab:ild`, `tab:lit` and extra figures to supplementary material
if needed.

## Honest framing
Do **not** claim CDR is a completely new algorithm. It is a post-hoc
inverse-propensity re-ranker in the lineage of Steck (2018) and Yang et al.
(2018). The contribution is the frozen protocol, validation-only selection,
do-no-harm rule, Pareto frontier, significance testing and reproducibility.
