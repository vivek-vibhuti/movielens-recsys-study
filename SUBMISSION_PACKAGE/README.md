# Submission package — MovieLens recommender study

Generated 2026-11-21. This folder contains a clean, submission-ready copy of
all deliverables. The main manuscript is `report/recsys_deep_eval_report.md`
(HTML: `report/recsys_deep_eval_report.html`).

**Private GitHub repository:** https://github.com/vivek-vibhuti/movielens-recsys-study
(commit `067211c`; keep private until acceptance, then share an anonymised fork
as the reproducibility artifact).

## Contents

### `report/` — manuscript
- `recsys_deep_eval_report.md` / `.html` — **main report** (Introduction, Related
  Work, Protocol, Models, CDR, Results with 11 tables, Limitations, Reproduction,
  References). This is the document to submit / format for IEEE.
- `Recommendation_Systems_Conference_Research_Report.*` — earlier deep-research
  background report (context, not the main manuscript).
- `recsys_evaluation_report.md` — early baseline report (context).

### `results/` — tables and raw numbers
- `recsys_all_results.md` — the unified 11-table summary.
- `baseline_multiseed.md/.json` — classical baselines over 3 seeds.
- `significance_results.md/.json` — paired-bootstrap model comparisons.
- `rating_classical_results.md/.json` — MAE/RMSE for the 5 required algorithms.
- `multiseed_results.md/.json` — 3-seed deep-model summary.
- `tuning_ml100k_*_full.json` — full 4-point grid search results.
- `seed_ml100k_*_full_s*.json` — per-seed full-grid deep results.
- `seed_ml1m_*.json` — ML-1M deep results.
- `debias_ml100k_*.json` — CDR / addpen / expo sweeps + bootstrap.
- `rating_results.json`, `recsys_results_r4*.txt` — raw baseline outputs.

### `presentation/`
- `Project_Presentation.pptx` — **15-slide PowerPoint** explaining the project
  from motivation to advanced results (rebuild with `code/make_ppt.py`).
- `Project_Explanation_15_Pages.pdf` / `.docx` — **15-page plain-language
  document** covering the whole project in detail, one topic per page
  (rebuild with `code/make_15page_doc.py`).
- `Project_Title_and_Abstract.pdf` — **2-page PDF** with the project title,
  an easy-language abstract, 3 alternative titles and key numbers in one minute
  (rebuild with `code/make_title_abstract_pdf.py`).
- `Comparative_Analysis_Movie_Recommendation_Complete_Report.pdf` — **complete
  descriptive PDF** with the full project title, a "what I have done so far"
  section, and **all 11 result tables + 4 figures** (rebuild with
  `code/make_complete_report_pdf.py`). This is the document to show the guide.
- `Project_Report_Maam_Format.pdf` — **12-page report in ma'am's requested
  format**: system architecture diagram, explicit objectives, literature review
  + research-gap table, working Streamlit UI, cold-start discussion, diversity
  (ILD), genre analysis, computational efficiency, final comparison and all
  11 tables (rebuild with `code/make_maam_format_report.py`).
- `Project_Slides_15_Format.pptx` — **15-slide PPT following the exact template
  'How to prepare slides.pptx'**: title, contents (12 fixed topics), background,
  critical findings, research gap, motivation, issues, objectives, methodology,
  roadmap, 3 multi-slide "works completed", references, publication &
  acknowledgement (rebuild with `code/make_format_ppt.py`).

### `ieee/`
- `ieee_paper.tex` — **two-column IEEEtran paper skeleton** with the exact
  project title, abstract prompt, all sections, all real tables and figures,
  and 11 verified IEEE references. Contains `TODO (in your own words)` prompts.
- `AUTHORING_GUIDE.md` — section-by-section guide to writing the paper in your
  own words and compiling on Overleaf.
- `figures/` — the 7 PNG figures used by the paper.

### `figures/`
- `workflow.svg` — experimental workflow diagram (for §3).
- `recsys_combined.svg` — accuracy + beyond-accuracy comparison chart.
- `debias_pareto.svg` — accuracy ↔ popularity-bias frontier.
- `recsys_results_r4.svg` — classical baseline chart.

### `code/` — reproducible pipeline
All scripts used to produce the results. Run `md2html.py` to rebuild HTML;
`make_report.py` regenerates all tables/charts and injects them into the report.

### `docs/`
- `ICDM2027_submission.md` — target venue plan, 10-page structure, abstract,
  compliance checklist, full-grid results.
- `PROJECT_STATUS.md` — complete work log and honest limitations.
- `RECBOLE_PATCHES.md` — the 5 site-packages patches + torch.load shim.
- `GPU_SETUP.md` — CUDA venv setup for the RTX 4050.
- `requirements.txt`, `apply_recbole_patches.py` — environment reproduction.

## Key numbers (ML-100K, frozen temporal leave-one-out, k=10)

| Model | HR@10 | NDCG@10 | Coverage@10 |
|---|---:|---:|---:|
| SASRec (tuned, 3 seeds) | 0.1316 ± 0.0038 | 0.0579 ± 0.0009 | 0.5412 |
| BERT4Rec (tuned, 3 seeds) | 0.1139 ± 0.0033 | 0.0557 ± 0.0008 | 0.3748 |
| LightGCN (tuned, 3 seeds) | 0.1001 ± 0.0039 | 0.0491 ± 0.0029 | 0.0840 |
| ALS (3 seeds) | 0.0888 | 0.0438 | 0.4131 |

CDR/expo (λ selected on validation, test once): significant coverage gains
(up to +0.0472, p<0.001) at no significant accuracy loss. See Table 7 and
`debias_pareto.svg`.

## Status (updated 2026-11-21)
- [x] ML-100K study and template alignment: **complete**
- [x] Full 4-point grids, 3-seed runs, significance tests: **complete**
- [x] Pushed to private GitHub repo `movielens-recsys-study` (commit `067211c`)
- [~] ICDM 2027 preparation: in progress (see ICDM2027_submission.md)
- [ ] Remaining: stronger debiasing baselines (learned re-ranker, popularity-estimator
      sensitivity, head/tail user fairness), then IEEE 10-page formatting in May 2027

## Comparison: what is improved, what is novel

| Aspect | Typical practice | This project |
|---|---|---|
| Protocol | Model-specific splits/sampling | One frozen temporal leave-one-out for all 9 models |
| Tuning | Test used for selection | Validation-only 4-point grids; test touched once |
| Variance | Single seed | 3 seeds (mean ± std) + paired bootstrap |
| Metrics | Accuracy only | + coverage, AvgPop, Tail%, Precision@10, MAE/RMSE |
| Debiasing | Fixed-strength re-ranker | CDR + 2 ablations, λ sweep, do-no-harm, Pareto, significance |

**Novel packaging (not a new algorithm):**
- Do-no-harm λ selection (largest λ with ≤1% NDCG loss).
- Explicit accuracy↔bias Pareto frontier with two ablations under one protocol.
- Bootstrap significance testing on beyond-accuracy metrics (coverage).

**Improved rigor (not novelty):** frozen protocol, validation-only tuning,
3 seeds, error bars, MAE/RMSE + Precision, honest negative results.

## Honest novelty / readiness note
The manuscript is **submission-shaped but not yet camera-ready**: CDR is a
post-hoc inverse-propensity re-ranker in the lineage of Steck (2018) and Yang
et al. (2018). The contribution is the *reproducible comparison, do-no-harm
selection and Pareto framing*, not a new algorithm. Frame it accordingly.
