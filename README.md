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

CDR / expo re-ranking (λ selected on validation, test touched once) gives
significant coverage gains (up to +0.0472, p<0.001) at no significant accuracy
loss.

## Status (2026-11-21)
- [x] ML-100K study, template alignment, full 4-point grids, 3 seeds, significance
- [x] ICDM 2027 plan and abstract draft
- [~] Remaining: stronger debiasing baselines, IEEE 10-page formatting (May 2027)

## What is improved vs. typical practice

| Aspect | Typical recommender comparison | This project |
|---|---|---|
| Protocol | Each model often gets its own split / sampling | **One frozen temporal leave-one-out** across all 9 models, validated in two independent implementations |
| Tuning | Test set used for model selection | **Validation-only** 4-point grids; test touched **once** per model |
| Variance | Single seed, point estimates | **3 seeds** (mean ± std) + paired bootstrap over users |
| Metrics | Accuracy only (HR/NDCG) | Accuracy **+** coverage, average popularity, tail %, **Precision@10**, **MAE/RMSE** track |
| Baselines | A few models | All required 5 algorithms + ALS + 3 deep models |
| Debiasing | One re-ranker, fixed strength | CDR + 2 ablations, λ sweep, **do-no-harm** rule, Pareto frontier, significance tests |
| Reproducibility | Often incomplete | Scripts, patches doc, GPU setup, private repo, submission package |

## What is genuinely novel vs. what is improved rigor

**Novel contribution (packaging, not a new algorithm):**
- A **do-no-harm selection rule** for a debiasing re-ranker: choose the largest λ
  whose NDCG loss stays within 1%, instead of an arbitrary λ.
- An explicit **accuracy ↔ popularity-bias Pareto frontier** with two ablations
  (multiplicative CDR, additive `addpen`, exposure-style `expo`) evaluated under
  the *same* frozen protocol.
- **Paired-bootstrap significance testing** on beyond-accuracy metrics (coverage),
  which debiasing papers rarely report.

**Improved rigor (not novelty):**
- Identical frozen protocol, validation-only tuning, 3 seeds, error bars.
- MAE/RMSE + Precision for the classical algorithms and full grid search.
- Honest reporting that tuned BERT4Rec < default, and that ALS's original
  single-seed score was lucky.

**Honest bottom line:** CDR itself is a post-hoc inverse-propensity re-ranker in
the lineage of Steck (2018) and Yang et al. (2018) — we cite them. The paper's
value is the rigorous, reproducible comparison and the do-no-harm/Pareto
framing, **not** a claim of inventing a fundamentally new algorithm. Reviewers
should see a strong empirical study, not a novelty overclaim.

See [`SUBMISSION_PACKAGE/README.md`](SUBMISSION_PACKAGE/README.md) for the full
file index, reproduction commands, and limitations.
