# Comparative Analysis of Machine Learning Techniques for Personalized Movie Recommendation

IEEE conference paper: a reproducible comparison of classical and deep movie
recommenders under one frozen temporal protocol, with a post-hoc debiasing
re-ranker (CDR), beyond-accuracy metrics, 3-seed significance testing, and
MAE/RMSE rating prediction.

**Paper source:** [`IEEE_Paper/ieee_paper.tex`](IEEE_Paper/ieee_paper.tex)
(+ `IEEE_Paper/references.bib`, figures in `IEEE_Paper/figures/`)

## Repo layout — code, dataset, output, paper

| Folder / files | Contents |
|---|---|
| `data/` | MovieLens-100K (`data/ml-100k/`), MovieLens-1M (`data/ml-1m/`), RecBole-formatted copies (`data/recbole/ml100k/`, `data/recbole/ml1m/`) |
| `*.py` (root) | Full reproducible pipeline: evaluation, tuning, multi-seed runs, debiasing, significance, rating prediction, diversity |
| `*.json`, `*_results.md`, `recsys_results_r4*.txt`, `*.svg` (root) | Output: all experiment results (tuning grids, 3-seed runs, debiasing, significance, MAE/RMSE, ILD/genre) |
| `IEEE_Paper/` | Latest IEEEtran conference paper (`.tex` + `.bib` + figures) |
| `requirements.txt`, `GPU_SETUP.md`, `RECBOLE_PATCHES.md` | Environment and RecBole patch notes |

## Code

- `recsys_eval.py` — core pipeline: data loading, frozen temporal split,
  full-sort evaluation, all 9 models (Popularity, User-KNN, Item-KNN, SVD,
  Hybrid, ALS, SASRec, BERT4Rec, LightGCN)
- `recbole_benchmark.py` / `recbole_tune.py` / `apply_recbole_patches.py` — RecBole deep models
- `tune_seed.py`, `run_multiseed.py`, `chunk_seed.py`, `aggregate_baselines.py` — tuning + 3-seed runs
- `debias_layer.py` — CDR / additive / exposure re-ranking with do-no-harm λ selection
- `significance_tests.py` — paired bootstrap (10,000 user resamples)
- `classical_rating_eval.py`, `rating_eval.py` — MAE/RMSE rating-prediction track
- `diversity_analysis.py` — intra-list diversity (ILD) and genre analysis
- `eval_checkpoint.py`, `extract_valid_scores.py` — checkpoint / validation-score evaluation
- `recommendation_app.py` — demo app

## Headline results (ML-100K, temporal leave-one-out, k=10)

| Model | HR@10 | NDCG@10 | Coverage@10 |
|---|---:|---:|---:|
| SASRec (tuned, 3 seeds) | 0.1316 ± 0.0038 | 0.0579 ± 0.0009 | 0.4814 |
| BERT4Rec (tuned, 3 seeds) | 0.1139 ± 0.0033 | 0.0557 ± 0.0008 | 0.3833 |
| LightGCN (tuned, 3 seeds) | 0.1001 ± 0.0039 | 0.0491 ± 0.0029 | 0.0767 |
| ALS (3 seeds) | 0.0888 | 0.0438 | 0.4112 |

CDR / expo re-ranking (λ selected on validation, test touched once) gives
significant coverage gains (up to +0.0472, p<0.001) at no significant accuracy
loss. Full tables: `recsys_all_results.md`, `significance_results.md`.

## Protocol (summary)

- Frozen temporal leave-one-out: last item = test, second-last = validation,
  earlier = train; ties broken by item ID. Full-sort evaluation, k=10.
- Validation-only tuning (4-point grids); test evaluated once per selected
  configuration. Seeds 2026, 2027, 2028; paired bootstrap significance.
- Ranking keeps ratings ≥4; rating prediction uses all ratings 1–5.

## Build the paper

Requires a LaTeX install with `IEEEtran` (e.g. TeX Live / MiKTeX):

```powershell
cd IEEE_Paper
pdflatex ieee_paper.tex
bibtex ieee_paper
pdflatex ieee_paper.tex
pdflatex ieee_paper.tex
```
