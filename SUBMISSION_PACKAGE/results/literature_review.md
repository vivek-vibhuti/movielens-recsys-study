| Author/Year | Method | Dataset | Metrics | Major Finding | Limitation |
|---|---|---|---|---|---|
| Hu et al., 2008 | ALS implicit MF | various implicit datasets | ranking accuracy | confidence weighting makes implicit feedback tractable | accuracy-focused; no bias analysis |
| Cremonesi et al., 2010 | PureSVD | MovieLens, Netflix | precision/recall at top-N | simple SVD is a strong top-N baseline | no temporal protocol; single-seed |
| Kang & McAuley, 2018 | SASRec | MovieLens, Amazon | HR, NDCG | self-attention captures sequences efficiently | accuracy only; different splits per model |
| Sun et al., 2019 | BERT4Rec | 4 public datasets | HR, NDCG, MRR | bidirectional masked modelling improves sequential recommendation | no popularity-bias analysis |
| He et al., 2020 | LightGCN | Amazon, LastFM, MovieLens | recall, NDCG | simplifying GCN improves CF | accuracy-focused; popularity concentration not studied |
| Steck, 2018 | Calibrated recommendations | industrial logging data | calibration, accuracy | post-processing can align recommendation mix with user profile | genre calibration, not a do-no-harm Pareto analysis |
| Yang et al., 2018 | IPS evaluation | 3 implicit datasets | unbiased metrics | inverse propensity reduces evaluation bias | evaluation-focused, not a re-ranker |
| Abdollahpouri et al., 2020 | popularity lift / miscalibration | MovieLens, Yahoo Movies | popularity lift, miscalibration | niche users suffer the most popularity bias | no deep-model comparison under one protocol |
| Zhao et al., 2021 (RecBole) | framework | 28 benchmark datasets | multiple | standardised implementations and evaluation | framework, not a comparative study |

**Research gap:** Existing recommender-system studies often focus mainly on accuracy, use different train/test protocols, report single-seed results, provide limited analysis of popularity bias, do not consistently test statistical significance, and do not always provide complete reproducibility.

**Our contribution:** This project addresses these issues through a frozen temporal evaluation protocol, nine recommendation approaches, validation-only hyperparameter selection, three random seeds, beyond-accuracy evaluation, paired bootstrap significance testing, popularity-bias re-ranking, Pareto analysis, and a reproducible implementation with a private repository and a clean submission package.
