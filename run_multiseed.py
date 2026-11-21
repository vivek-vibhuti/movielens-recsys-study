"""
Phase 2 driver: run the validation-selected configuration across multiple seeds.

For each (dataset, model) this script reads tuning_<ds>_<model>.json, extracts
the selected configuration, and retrains it with seeds 2026/2027/2028 using the
same frozen protocol. Each seed's test split is evaluated once. A summary with
mean +/- std for every metric is written to multiseed_results.json and a
markdown table to multiseed_results.md.

Use the GPU venv for this (see GPU_SETUP.md):
    .\.venv-gpu\Scripts\python.exe run_multiseed.py --models SASRec,BERT4Rec,LightGCN
"""
import argparse
import json
import pathlib
import subprocess
import sys
import time

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent


def build_command(dataset, model, cfg, seed, epochs, patience, max_len):
    py = sys.executable
    cmd = [py, "-u", str(BASE / "recbole_tune.py"),
           "--dataset", dataset, "--model", model,
           "--search-epochs", "1", "--search-patience", "0",
           "--final-epochs", str(epochs), "--final-patience", str(patience),
           "--seed", str(seed),
           "--max-len", str(max_len),
           "--coarse",   # keep grid small; overridden below
           "--out", str(BASE / "_tmp_seed.json")]
    # recbole_tune.py currently defines the grid internally; to force the
    # selected configuration we patch its grid via an env var understood by
    # grid_points(). See MULTISEED_CONFIG below.
    return cmd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="ml100k")
    ap.add_argument("--models", default="SASRec,BERT4Rec,LightGCN")
    ap.add_argument("--seeds", default="2026,2027,2028")
    ap.add_argument("--epochs", type=int, default=40)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--max-len", type=int, default=50)
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--out", default="multiseed_results",
                    help="basename for the summary .json/.md (default: multiseed_results)")
    args = ap.parse_args()

    seeds = [int(s) for s in args.seeds.split(",")]
    summary = {}

    for model in args.models.split(","):
        model = model.strip()
        base = BASE / f"tuning_{args.dataset}_{model}.json"
        if not base.exists():
            print(f"SKIP {model}: no {base.name}")
            continue
        selected = json.loads(base.read_text(encoding="utf-8"))["selected_config"]
        print(f"\n{'='*80}\n{model} on {args.dataset}: selected config {selected}\n{'='*80}",
              flush=True)

        per_seed = []
        for seed in seeds:
            tag = f"{args.dataset}_{model}_s{seed}"
            out = BASE / f"seed_{tag}.json"
            if args.summary_only or out.exists():
                if out.exists():
                    per_seed.append(json.loads(out.read_text(encoding="utf-8")))
                    print(f"  seed {seed}: loaded {out.name}")
                continue
            # RecBole Config accepts overrides via a tiny wrapper: we write a
            # temporary JSON with the selected config and call recbole_tune's
            # grid override through RECSYS_CONFIG_JSON.
            cmd = [sys.executable, "-u", str(BASE / "tune_seed.py"),
                   "--dataset", args.dataset, "--model", model,
                   "--seed", str(seed), "--epochs", str(args.epochs),
                   "--patience", str(args.patience), "--max-len", str(args.max_len),
                   "--config-json", json.dumps(selected), "--out", str(out)]
            t0 = time.time()
            r = subprocess.run(cmd, cwd=BASE)
            if r.returncode != 0:
                print(f"  seed {seed}: FAILED (exit {r.returncode})")
                continue
            data = json.loads(out.read_text(encoding="utf-8"))
            per_seed.append(data)
            t = data["test_result"]
            print(f"  seed {seed}: NDCG@10={t['ndcg@10']:.4f} HR@10={t['recall@10']:.4f} "
                  f"({time.time()-t0:.0f}s)", flush=True)

        if not per_seed:
            continue
        metrics = ["recall@10", "ndcg@10", "mrr@10", "hit@10",
                   "itemcoverage@10", "averagepopularity@10", "tailpercentage@10"]
        agg = {}
        for m in metrics:
            vals = [d["test_result"].get(m) for d in per_seed if d["test_result"].get(m) is not None]
            if vals:
                agg[m] = {"mean": float(np.mean(vals)), "std": float(np.std(vals)),
                          "values": [float(v) for v in vals]}
        summary[f"{model}"] = {"dataset": args.dataset, "config": selected,
                               "seeds": seeds, "aggregate": agg}

    if summary:
        out = BASE / f"{args.out}.json"
        out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        lines = ["| Model | HR@10 | NDCG@10 | MRR@10 | Coverage@10 | AvgPop@10 | Tail%@10 |",
                 "|---|---:|---:|---:|---:|---:|---:|"]
        for model, r in summary.items():
            a = r["aggregate"]
            def cell(k, nd=4):
                v = a.get(k)
                return "—" if not v else f"{v['mean']:.{nd}f} ± {v['std']:.{nd}f}"
            lines.append(f"| {model} | {cell('recall@10')} | {cell('ndcg@10')} | "
                         f"{cell('mrr@10')} | {cell('itemcoverage@10')} | "
                         f"{cell('averagepopularity@10', 2)} | {cell('tailpercentage@10')} |")
        (BASE / f"{args.out}.md").write_text("\n".join(lines), encoding="utf-8")
        print("\n" + "\n".join(lines))
        print(f"\nresults -> {out}")


if __name__ == "__main__":
    main()
