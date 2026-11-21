"""Train ONE validation-selected configuration with a single seed (Phase 2)."""
import argparse
import json
import pathlib

import numpy as np

from recbole_tune import BASE, SCORES, K, build_config, train_once


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="ml100k")
    ap.add_argument("--model", required=True)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--epochs", type=int, default=40)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--max-len", type=int, default=50)
    ap.add_argument("--batch-size", type=int, default=256)
    ap.add_argument("--config-json", default=None,
                    help="the selected hyperparameter dict as a JSON string")
    ap.add_argument("--config-file", default=None,
                    help="path to a JSON file with the selected config")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.config_file:
        selected = json.loads(pathlib.Path(args.config_file).read_text(encoding="utf-8"))
    else:
        selected = json.loads(args.config_json)
    SCORES.mkdir(exist_ok=True)

    cfg = build_config(args.dataset, args.model, args.epochs, args.patience,
                       selected, args.seed, batch_size=args.batch_size,
                       max_len=args.max_len)
    valid_score, valid_result, test_result, extras = train_once(
        cfg, want_scores=True, log_prefix=f"{args.model} s{args.seed} ")

    stem = f"{args.dataset}_{args.model}_s{args.seed}"
    np.savez_compressed(SCORES / f"{stem}_k{K}.npz",
                        scores=extras["scores"], gt=extras["gt"],
                        pop=extras["pop"], n_items=extras["n_items"],
                        train_s=extras["train_s"])

    payload = {"dataset": args.dataset, "model": args.model, "seed": args.seed,
               "config": selected, "valid_score": float(valid_score),
               "test_result": {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                               for k, v in test_result.items()},
               "epochs_run": len(extras["curve"]),
               "best_epoch": max(extras["curve"], key=lambda x: x[1])[0] if extras["curve"] else -1,
               "train_seconds": round(extras["train_s"], 1)}
    pathlib.Path(args.out).write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"seed {args.seed} results -> {args.out}", flush=True)


if __name__ == "__main__":
    main()
