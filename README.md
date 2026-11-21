# MovieLens recommender study (ICDM 2027 preparation)

A reproducible comparison of classical and deep movie recommenders under one
frozen temporal protocol, with a post-hoc debiasing re-ranker (CDR), beyond-accuracy
metrics, 3-seed significance testing, and MAE/RMSE rating prediction.

**Full documentation:** [`SUBMISSION_PACKAGE/README.md`](SUBMISSION_PACKAGE/README.md)

## Repo layout
- `report/`-style deliverables and all results: see `SUBMISSION_PACKAGE/`
- `recsys_deep_eval_report.md` / `.html` — main manuscript (11 tables)
- `recsys_all_results.md` — unified results tables
- `code/` (root scripts) — full reproducible pipeline
- `docs/ICDM2027_submission.md` — venue plan, abstract, checklist

## Headline results (ML-100K, temporal leave-one-out, k=10)

| Model | HR@10 | NDCG@10 | Coverage@10 |
|---|---:|---:|---:|
| SASRec (tuned, 3 seeds) | 0.1316 ± 0.0038 | 0.0579 ± 0.0009 | 0.5412 |
| BERT4Rec (tuned, 3 seeds) | 0.1139 ± 0.0033 | 0.0557 ± 0.0008 | 0.3748 |
| LightGCN (tuned, 3 seeds) | 0.1001 ± 0.0039 | 0.0491 ± 0.0029 | 0.0840 |
| ALS (3 seeds) | 0.0888 | 0.0438 | 0.4131 |

CDR / expo re-ranking gives significant coverage gains (up to +0.1356, p<0.001)
at no significant accuracy loss.

## Status (2026-11-21)
- [x] ML-100K study, template alignment, full 4-point grids, 3 seeds, significance
- [x] ICDM 2027 plan and abstract draft
- [~] Remaining: stronger debiasing baselines, IEEE 10-page formatting (May 2027)

## Honest note
This is a rigorous, submission-shaped **empirical study**, not a claim of a
fundamentally new algorithm: CDR is a post-hoc inverse-propensity re-ranker in
the lineage of Steck (2018) and Yang et al. (2018). The contribution is the
reproducible comparison, do-no-harm selection, Pareto frontier, and honest
seed-variance analysis.

See [`SUBMISSION_PACKAGE/README.md`](SUBMISSION_PACKAGE/README.md) for the full
file index, reproduction commands, and limitations.
