"""Aggregate classical baseline results across seeds into mean +/- std."""
import json
import pathlib
import re

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent
METRICS = ["test_HR@10", "test_NDCG@10", "test_Precision@10", "test_MRR@10",
           "test_Coverage", "test_AvgPop@10", "test_Tail%@10"]


def family(name):
    n = name.split("(")[0].strip()
    return {"ItemKNN": "Item-KNN", "UserKNN": "User-KNN", "SVD": "SVD",
            "Hybrid": "Hybrid", "ALS": "ALS", "Popularity": "Popularity"}.get(n, n)


def load_seed(seed):
    p = BASE / f"recsys_results_r4_s{seed}.txt"
    out = {}
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) < 3 or not parts[0].startswith("ML-100K"):
            continue
        vals = {}
        for tok in parts[2:]:
            if "=" in tok:
                k, v = tok.split("=", 1)
                try:
                    vals[k.strip()] = float(v)
                except ValueError:
                    pass
        out[family(parts[1])] = vals
    return out


def main():
    per_seed = {s: load_seed(s) for s in (2026, 2027, 2028)}
    if not any(per_seed.values()):
        print("no per-seed baseline files found")
        return
    models = ["Popularity", "Item-KNN", "User-KNN", "SVD", "Hybrid", "ALS"]
    summary = {}
    lines = ["| Model | HR@10 | NDCG@10 | Precision@10 | MRR@10 | Coverage |",
             "|---|---:|---:|---:|---:|---:|"]
    for m in models:
        agg = {}
        for k in METRICS:
            vals = [per_seed[s][m].get(k) for s in per_seed if m in per_seed[s]
                    and per_seed[s][m].get(k) is not None]
            if vals:
                agg[k] = {"mean": float(np.mean(vals)), "std": float(np.std(vals)),
                          "n": len(vals)}
        summary[m] = agg
        def cell(k, nd=4):
            v = agg.get(k)
            return "—" if not v else f"{v['mean']:.{nd}f} ± {v['std']:.{nd}f}"
        lines.append(f"| {m} | {cell('test_HR@10')} | {cell('test_NDCG@10')} | "
                     f"{cell('test_Precision@10')} | {cell('test_MRR@10')} | "
                     f"{cell('test_Coverage')} |")
    (BASE / "baseline_multiseed.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")
    (BASE / "baseline_multiseed.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
