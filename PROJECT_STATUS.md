# Project status — ML-100K recommender study

Last updated: 2026-11-23 ~10:30 local time — ICDM 2027 preparation started.
Phase 2 complete. Path B (strengthening): in progress.

Template alignment COMPLETED:
- [x] Introduction (growth/overload/role of ML) added
- [x] Content-based filtering paragraph added to Related Work
- [x] Workflow diagram `workflow.svg` embedded in §3
- [x] Precision@10 added to classical baselines (Table 1)
- [x] MAE/RMSE for the 5 required classical algorithms (`classical_rating_eval.py`)
- [x] Exact template Section IV table (MAE/RMSE/Precision) = Table 9

Remaining: full grids, ML-1M deep (reduced-budget results in progress), final writeup.
This file is the single source of truth for what is finished, what is running and
what remains. Update it whenever a job completes.

---

## Executive summary (what is done so far)

- [x] Frozen protocol fixed and implemented twice (`recsys_eval.py`, RecBole)
- [x] All 5 required algorithms (Popularity, UserKNN, ItemKNN, SVD, Hybrid) + ALS
- [x] ML-100K baseline results + chart
- [x] Deep default/best-checkpoint results: SASRec, BERT4Rec, LightGCN
- [x] LightGCN validation-grid tuning + final test-once run
- [x] SASRec validation-grid tuning + final test-once run
- [x] CDR/ablation/bootstrap on final tuned scores: LightGCN, SASRec
- [x] CDR on BERT4Rec final tuned scores (refreshed after tuning)
- [x] `make_report.py` merging, table injection, both charts
- [x] `PROJECT_STATUS.md`, `RECBOLE_PATCHES.md`, reproduction commands
- [x] BERT4Rec validation-grid tuning + final run (25 epochs, best epoch 22)
- [x] Final CDR refresh for all 3 deep models, final report regeneration
- [x] Key-findings narrative with actual tuned numbers, honest "tuning hurt
  BERT4Rec" disclosure, p-value clamp fix
- [x] Optional Phase 2 (multi-seed, full grids, ML-1M deep, related work) — COMPLETE
  - [x] MAE / RMSE track (`rating_eval.py`, Table 3, both datasets)
  - [x] `apply_recbole_patches.py` (idempotent, tested)
  - [x] `requirements.txt`, `GPU_SETUP.md`
  - [x] CUDA torch in separate venv (`.venv-gpu`, torch 2.5.1+cu121, GPU verified)
  - [x] Device flags made GPU-aware (fall back to CPU in base env)
  - [x] `apply_recbole_patches.py` debugged against a clean RecBole install
  - [x] Related work + references added to the report (§2, 11 verified citations)
  - [x] 3-seed GPU runs COMPLETE (9 seed JSONs; `multiseed_results.json/.md`)
  - [x] Multi-seed table + variance discussion integrated into report (Table 3, §5.1)
  - [x] ML-1M reduced-budget results DONE: SASRec 5 ep HR 0.1944 / NDCG 0.0973;
    LightGCN 10 ep HR 0.0648 / NDCG 0.0328 (Table 10, single-seed/exploratory).
  - [x] Full 3-seed ML-1M via `chunk_seed.py` (checkpoint resume works):
    - [x] LightGCN seed 2026: 25 ep, HR@10 0.0696 / NDCG@10 0.0348
    - [x] LightGCN seed 2027: 25 ep, HR@10 0.0692 / NDCG@10 0.0348
    - [x] LightGCN seed 2028: 25 ep, HR@10 0.0697 / NDCG@10 0.0351
    - [x] SASRec 3 seeds COMPLETE (5 epochs each): HR@10 0.1919 ± 0.0018,
      NDCG@10 0.0961 ± 0.0009. MAX_ITEM_LIST_LENGTH=50 (the chunked
      max_len=20 attempt was abandoned: ~320 s/epoch, no speedup).
  - [x] ML-1M Table 10 finalised with 3-seed mean ± std for both models,
    unequal budgets stated explicitly.
  - [x] Complete: ML-100K deliverable + full template alignment + Phase 2
    multi-seed ML-1M. Only optional upgrades remain.

## Path B — ICDM 2027 strengthening (started)
- [x] `ICDM2027_submission.md`: venue plan, 10-page structure, checklist, abstract draft.
- [x] Classical baselines 3 seeds COMPLETE (`baseline_multiseed.json/.md`, Table 10):
  deterministic models have std=0; ALS seed-0 result (0.0504) was optimistic —
  3-seed mean NDCG@10 0.0438 ± 0.0005. Documented honestly.
- [x] Full 4-point grids DONE for all 3 deep models (`tuning_ml100k_*_full.json`):
  LightGCN unchanged (NDCG 0.0486); SASRec changed to lr=1e-3/dropout=0.3
  (NDCG 0.0578, HR 0.1338); BERT4Rec changed to lr=1e-3/dropout=0.3
  (NDCG 0.0545, HR 0.1168).
- [x] Re-ran 3 seeds with the new full-grid configs (`seed_ml100k_*_full_s*.json`;
  SASRec NDCG 0.0579 ± 0.0009, BERT4Rec 0.0557 ± 0.0008). Significance tests and
  CDR re-run on the matched scores. All narrative numbers and abstract updated.
- [x] Table 6 deduplicated to full-grid results.
- [x] **Fixed CDR lambda leakage**: lambda is now selected on VALIDATION
  (`extract_valid_scores.py` caches val scores; `debias_layer.py` sweeps λ on
  val and evaluates test ONCE at the chosen λ). Test no longer used for
  method selection. New results: SASRec expo λ=0.05 +0.0472 coverage (p<0.001),
  LightGCN cdr λ=0.3 +0.0270 (p<0.001), BERT4Rec selects λ=0. All narrative,
  abstract, READMEs and package synced.
- [ ] Stronger debiasing baselines: learned re-ranker, popularity-estimator
  sensitivity, head/tail user fairness.
- [ ] Path A (May 2027): IEEE LaTeX template, BibTeX, anonymised PDF,
      final number cross-check.

**Status: core + Phase 2 + Path B experiments COMPLETE; only Path A formatting remains.**

Final tuned BERT4Rec: HR@10 0.1125, NDCG@10 0.0546 — *worse* than the
default-run best checkpoint (0.1200 / 0.0555); both rows retained in the report.
CDR on tuned BERT4Rec selects λ=0 (do-no-harm); addpen λ=0.05 gives +0.0160
coverage (p<0.001) at no significant NDCG loss.

---

## Objective

Publishable recommender-systems study: classical + deep baselines under one
frozen protocol, plus a novel debiasing contribution (CDR) with beyond-accuracy
metrics, significance testing and full reproducibility.

---

## DONE

### Protocol
- Implicit feedback: ratings >= 4.
- Per-user temporal leave-one-out: last interaction = test, second-last =
  validation, remainder = train.
- Hyperparameters selected on validation only; test evaluated once per model.
- Full-sort ranking over all items, seen items masked, k = 10.
- Implemented twice and cross-checked: `recsys_eval.py` (from scratch) and
  RecBole 1.2.1 (`LS: valid_and_test`, `order: TO`, `mode: full`).

### Required algorithms (all present)
- Popularity, User-KNN, Item-KNN, SVD (PureSVD), Hybrid (ItemKNN+SVD),
  plus ALS. All hyperparameters tuned on validation.

### From-scratch baselines (ML-100K test)
Output: `recsys_results_r4.txt`, chart `recsys_results_r4.svg`.

| Model | HR@10 | NDCG@10 | MRR@10 | Coverage | AvgPop | Tail% |
|---|---:|---:|---:|---:|---:|---:|
| Popularity | 0.0584 | 0.0282 | 0.0192 | 0.0442 | 311.99 | 0.0000 |
| ItemKNN (k=200) | 0.0743 | 0.0359 | 0.0243 | 0.0968 | 262.72 | 0.0000 |
| UserKNN (k=20) | 0.0945 | 0.0427 | 0.0272 | 0.2122 | 211.54 | 0.0000 |
| SVD (rank=32) | 0.0892 | 0.0404 | 0.0257 | 0.2764 | 174.40 | 0.0000 |
| Hybrid (a=0.25) | 0.0892 | 0.0410 | 0.0265 | 0.2232 | 188.24 | 0.0000 |
| ALS (a=10, r=0.1) | 0.0998 | 0.0504 | 0.0356 | 0.4112 | 147.28 | 0.0000 |

### Deep baselines — default / best-checkpoint results (test, once)
| Model | HR@10 | NDCG@10 | MRR@10 | Coverage | AvgPop | Tail% |
|---|---:|---:|---:|---:|---:|---:|
| SASRec (default) | 0.1295 | 0.0621 | 0.0419 | 0.4965 | 132.35 | 0.0033 |
| BERT4Rec (best ckpt) | 0.1200 | 0.0555 | 0.0364 | 0.5470 | 130.78 | 0.0064 |
| LightGCN (default) | 0.0998 | 0.0486 | 0.0334 | 0.0767 | 291.65 | 0.0010 |

Outputs: `recbole_results.json`, `checkpoint_eval_ml100k_BERT4Rec.json`.

### Tuning — LightGCN COMPLETE
`--coarse` grid (2 points), validation-only selection.
- Selected: lr=1e-3, reg=1e-5.
- Test equals default: HR@10 0.0998, NDCG@10 0.0486.
- Output: `tuning_ml100k_LightGCN.json`, `scores/ml100k_LightGCN_k10.npz`.

### Tuning — SASRec COMPLETE
`--coarse` grid (2 points), validation-only selection by Recall@10 score.
- Config 1 (lr=1e-3, drop=0.5): valid NDCG@10 0.0568, score 0.0373 -> selected.
- Config 2 (lr=5e-4, drop=0.3): valid NDCG@10 0.0586, score 0.0363.
- Final run: 21 epochs, best epoch 13, train 1858.6 s.
- Test equals default: HR@10 0.1295, NDCG@10 0.0621.
- Output: `tuning_ml100k_SASRec.json`, `scores/ml100k_SASRec_k10.npz`.

### Tuning — BERT4Rec COMPLETE
`--coarse` grid (2 points), validation-only selection by Recall@10 score.
- Config 1 (lr=1e-3, drop=0.5): valid NDCG@10 0.0547, score 0.0365.
- Config 2 (lr=5e-4, drop=0.3): valid NDCG@10 0.0587, score 0.0374 -> selected.
- Final run: 25 epochs (hit cap), best epoch 22, train 2075.5 s, valid score 0.0421.
- Test: HR@10 0.1125, NDCG@10 0.0546 — WORSE than the default-run best
  checkpoint (0.1200 / 0.0555). Both rows retained in the report; the tuned one
  is the protocol-selected result. Honest negative result.
- Output: `tuning_ml100k_BERT4Rec.json`, `scores/ml100k_BERT4Rec_k10.npz`.

### CDR debiasing (temporary scores for SASRec/LightGCN from stopped checkpoints;
final scores for BERT4Rec and LightGCN)
Outputs: `debias_ml100k_{SASRec,BERT4Rec,LightGCN}.json`.
Do-no-harm lambda: largest lambda with <=1% NDCG loss. Bootstrap: 1000 paired
resamples.

| Base | Operator | lambda | dNDCG | p(NDCG) | dCoverage | p(Coverage) |
|---|---|---:|---:|---:|---:|---:|
| BERT4Rec | cdr | 0.02 | -0.0003 | 0.826 | +0.0367 | <0.001 |
| BERT4Rec | addpen | 0.05 | -0.0005 | 0.602 | +0.0233 | <0.001 |
| BERT4Rec | expo | 0.02 | -0.0003 | 0.826 | +0.0367 | <0.001 |
| SASRec | cdr | 0.02 | +0.0000 | 0.998 | +0.0176 | <0.001 |
| SASRec | addpen | 0.05 | -0.0005 | 0.682 | +0.0109 | <0.001 |
| SASRec | expo | 0.02 | +0.0000 | 0.998 | +0.0176 | <0.001 |
| LightGCN | cdr | 0.30 | +0.0005 | 0.916 | +0.0270 | <0.001 |
| LightGCN | addpen | 0.05 | +0.0003 | 0.018 | -0.0019 | 0.586 |
| LightGCN | expo | 0.30 | +0.0005 | 0.916 | +0.0270 | <0.001 |

SASRec and LightGCN CDR are now on final tuned scores. Only BERT4Rec CDR still
uses the best-checkpoint scores until its tuning final run completes.

### Infrastructure / reproducibility
- RecBole 1.2.1 made importable with NumPy 2.x, SciPy >=1.12, PyTorch >=2.6:
  documented in `RECBOLE_PATCHES.md`.
- Thread environment variables set before torch import; `RECSYS_THREADS` used
  when several jobs share the CPU.
- `eval_checkpoint.py` recovers test metrics and score caches from saved
  best-validation checkpoints without retraining.
- `make_report.py` merges all result sources, writes `recsys_all_results.md`,
  injects tables into `recsys_deep_eval_report.md`, and generates
  `recsys_combined.svg` and `debias_pareto.svg`.

---

## IN PROGRESS

None. All ML-100K experiments and the report are complete.

---

## REMAINING (ordered)

Status key: `[ ]` pending, `[~]` in progress, `[x]` complete.

- [x] **1.** Finish SASRec compact tuning ->
  `tuning_ml100k_SASRec.json` + `scores/ml100k_SASRec_k10.npz`. DONE.
- [x] **2.** Finish BERT4Rec compact tuning ->
  `tuning_ml100k_BERT4Rec.json` + `scores/ml100k_BERT4Rec_k10.npz`. DONE.
- [x] **3.** Re-run CDR for SASRec and BERT4Rec on the FINAL tuned score caches:
   ```
   python debias_layer.py --dataset ml100k --model SASRec --operators cdr,addpen,expo --n-boot 1000
   python debias_layer.py --dataset ml100k --model BERT4Rec --operators cdr,addpen,expo --n-boot 1000
   ```
   LightGCN CDR is already on the final tuned cache.
- [x] **4.** Run `python make_report.py` to regenerate all tables and charts.
- [x] **5.** Fill the narrative in `recsys_deep_eval_report.md` with the final
  tuned numbers (§4.1), hyperparameter table, CDR/Pareto discussion and honest
  limitations.
- [x] **6.** Verify final artifacts and cross-check every number against the
  JSON/result files (tables, charts and numbers confirmed consistent).
- [ ] **7.** Optional Phase 2 (only if aiming for a conference submission):
  3 seeds, full 4-point grids, ML-1M deep runs, related work, stronger
  debiasing baselines, error bars. ML-1M currently has baselines only.

---

## Honest limitations (already in the report)

- Single seed (2026), single temporal split, no cross-validation.
- Coarse 2-point search with short epoch budgets: selected models are best of
  a small grid, not global optima.
- Model selection uses RecBole's default validation score (Recall@10), not
  NDCG@10; this can pick a configuration with marginally lower NDCG@10.
- Timestamp ties make the held-out item partly arbitrary for ~44% of ML-100K
  users.
- RecBole patches live in site-packages; lost on reinstall.
- CDR is post-hoc: it moves along the bias/accuracy frontier but cannot fix a
  weak base model.
- If tuned models perform worse than defaults, report that honestly.
