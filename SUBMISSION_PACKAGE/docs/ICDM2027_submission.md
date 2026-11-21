# ICDM 2027 submission plan — working draft

Target: **IEEE International Conference on Data Mining (ICDM 2027)**, Brisbane,
15–18 Nov 2027. Abstract/paper deadline **6 June 2027** (AoE) — verify at
`icdm2027.org` before relying on it. 10 pages, IEEE 2-column, double-blind.

Working title (choose one):
1. *A Frozen-Protocol Comparison of Classical and Deep Movie Recommenders with
   a Do-No-Harm Debiasing Re-ranker*
2. *Beyond Accuracy: Comparing Recommenders under a Temporal Protocol and
   Calibrated Inverse-Propensity Re-ranking*
3. *Calibrated Debiasing Re-ranking for Movie Recommendation: A Reproducible
   Comparison under a Frozen Temporal Protocol*

## Proposed 10-page structure

1. **Introduction** (1 page) — information overload, recommendation as ML
   problem, contributions (frozen protocol; classical vs deep; beyond accuracy;
   CDR with do-no-harm selection).
2. **Related Work** (1.5 pages) — CF, content-based, MF, sequential
   (SASRec/BERT4Rec), graph CF (LightGCN), popularity bias/calibration
   (Steck 2018, Abdollahpouri 2020, Schnabel 2016, Yang 2018), RecBole.
3. **Preliminaries & Protocol** (1 page) — implicit feedback, temporal
   leave-one-out, full-sort evaluation, metrics (HR/NDCG/MRR/Precision +
   Coverage/AvgPop/Tail%), MAE/RMSE secondary track.
4. **Models** (1 page) — 5 classical + ALS; 3 deep; CDR formulation and
   ablations (`addpen`, `expo`), do-no-harm λ rule.
5. **Experimental Setup** (1 page) — datasets, hyperparameters/grids, seeds,
   hardware, environment patches, reproducibility.
6. **Results** (2.5 pages) — Tables 1–2 (accuracy/beyond), Table 3 (3-seed),
   Table 4 (significance), Table 5 (MAE/RMSE), Tables 7–8 (CDR + Pareto),
   Tables 10–11 (ML-1M, baselines seeds), workflow diagram + Pareto chart.
7. **Discussion** (1 page) — why sequential wins on accuracy, LightGCN's bias,
   seed variance > tuning gaps, when debiasing helps/hurts, limitations.
8. **Conclusion & Future Work** (0.5 page) — best model, personalization,
   future: more seeds, full grids, learned re-ranker, ML-1M full runs.

References: 11 verified papers already in `recsys_deep_eval_report.md` §References.
Convert to IEEE BibTeX before camera-ready.

## Compliance checklist (double blind)
- [ ] No author names/affiliations in the PDF or metadata.
- [ ] No self-citations in first person ("our previous work [x]") — rephrase.
- [ ] IEEE 2-column template, ≤ 10 pages including references.
- [ ] All figures/vectors readable in print (SVG → PDF, 300 dpi).
- [ ] Reproducibility: anonymised GitHub/Zenodo link *after* acceptance, not in submission.
- [ ] Abstract ≤ 150–200 words; include 3–4 quantitative results.

## Abstract draft (≈170 words — numbers filled from the current results)

> Recommender systems are routinely compared on accuracy alone, yet models that
> optimise the same objective can differ sharply in catalog coverage and
> popularity bias. We present a reproducible comparison of six classical and
> three deep recommenders under a single frozen temporal leave-one-out protocol
> on MovieLens-100K, with a secondary MovieLens-1M study. Hyperparameters are
> selected on validation only and the test split is evaluated once. Across
> three seeds, SASRec achieves NDCG@10 0.0579 ± 0.0009 and HR@10 0.1316 ±
> 0.0038, outperforming the 3-seed ALS mean (0.0438 / 0.0888), while a paired
> bootstrap shows the deep models occupy a narrow accuracy band. We then
> introduce Calibrated Debiasing Re-ranking (CDR), a post-hoc inverse-propensity
> re-ranker with a single strength parameter λ selected by a do-no-harm rule.
> with λ selected on validation and test touched once, CDR and its ablations
> yield significant coverage gains (up to +0.0472, p < 0.001) at no significant
> NDCG loss. We report the full accuracy/bias
> Pareto frontier, two ablations, MAE/RMSE for the classical algorithms, and
> all limitation details needed to reproduce the study.

## Full-grid results (Path B, completed 21 Nov 2026)
- LightGCN: lr=1e-3, reg=1e-5 — unchanged; test NDCG@10 0.0486.
- SASRec: **lr=1e-3, dropout=0.3** (changed from 0.5); test NDCG@10 0.0578,
  HR@10 0.1338.
- BERT4Rec: **lr=1e-3, dropout=0.3** (changed from 5e-4); test NDCG@10 0.0545,
  HR@10 0.1168.
- Because the selected configs changed, the 3-seed runs are being repeated
  with the full-grid configs (`seed_ml100k_*_full_s*.json`) so that the
  significance tests, seed variance and Table 1 all describe the same models.

## Remaining work before 6 June 2027
- [~] Path B: full 4-point grids DONE; re-seeding with new configs (running);
      stronger debiasing baselines (pending).
- [ ] Path A (May 2027): LaTeX IEEE template, final figures, BibTeX,
      anonymised PDF, abstract polish, final number cross-check.
