"""Build data/metrics.json from verified result files (no hard-coded numbers)."""
import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "webapp_demo" / "data"


def mean(vals):
    return float(np.mean(vals)) if vals else None


metrics = {}

bl = json.loads((ROOT / "baseline_multiseed.json").read_text(encoding="utf-8"))
for key, label in (("Popularity", "Popularity"), ("User-KNN", "User-KNN"),
                   ("Item-KNN", "Item-KNN"), ("SVD", "SVD"),
                   ("Hybrid", "Hybrid"), ("ALS", "ALS")):
    if key in bl:
        metrics[label] = {
            "hr": bl[key]["test_HR@10"]["mean"],
            "ndcg": bl[key]["test_NDCG@10"]["mean"],
            "coverage": bl[key]["test_Coverage"]["mean"],
            "avgpop": bl[key]["test_AvgPop@10"]["mean"],
            "seeds": bl[key]["test_HR@10"]["n"],
        }

for model in ("SASRec", "BERT4Rec"):
    vals = {k: [] for k in ("hr", "ndcg", "coverage", "avgpop")}
    for s in (2026, 2027, 2028):
        p = ROOT / f"seed_ml100k_{model}_full_s{s}.json"
        if p.exists():
            t = json.loads(p.read_text(encoding="utf-8"))["test_result"]
            vals["hr"].append(t["recall@10"]); vals["ndcg"].append(t["ndcg@10"])
            vals["coverage"].append(t["itemcoverage@10"]); vals["avgpop"].append(t["averagepopularity@10"])
    metrics[model] = {"hr": mean(vals["hr"]), "ndcg": mean(vals["ndcg"]),
                      "coverage": mean(vals["coverage"]), "avgpop": mean(vals["avgpop"]),
                      "seeds": len(vals["hr"])}

vals = {k: [] for k in ("hr", "ndcg", "coverage", "avgpop")}
for s in (2026, 2027, 2028):
    p = ROOT / f"seed_ml100k_LightGCN_s{s}.json"
    if p.exists():
        t = json.loads(p.read_text(encoding="utf-8"))["test_result"]
        vals["hr"].append(t["recall@10"]); vals["ndcg"].append(t["ndcg@10"])
        vals["coverage"].append(t["itemcoverage@10"]); vals["avgpop"].append(t["averagepopularity@10"])
metrics["LightGCN"] = {"hr": mean(vals["hr"]), "ndcg": mean(vals["ndcg"]),
                       "coverage": mean(vals["coverage"]), "avgpop": mean(vals["avgpop"]),
                       "seeds": len(vals["hr"])}

(DATA / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
for k, v in metrics.items():
    print(f"{k:<12} HR={v['hr']:.4f} NDCG={v['ndcg']:.4f} Cov={v['coverage']:.4f} seeds={v['seeds']}")
