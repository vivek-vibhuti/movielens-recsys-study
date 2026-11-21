"""
Train ONE seed in resumable chunks (used for the long ML-1M deep runs).

Each invocation trains from the checkpoint's next epoch up to --chunk-end,
saves the training state to a resume file, and keeps the best-validation model
in a separate file. The last chunk evaluates test ONCE from the best file.

Example:
  python chunk_seed.py --dataset ml1m --model SASRec --seed 2026 \
      --chunk-end 8 --total-epochs 25 --batch-size 256 --config-json '{...}' \
      --resume ckpt/resume.json --best ckpt/best.pth --out seed.json --final
"""
import argparse
import json
import pathlib
import time

import numpy as np

from recbole_tune import BASE, SCORES, K, build_config, _extract


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="ml1m")
    ap.add_argument("--model", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--chunk-end", type=int, required=True)
    ap.add_argument("--total-epochs", type=int, default=25)
    ap.add_argument("--patience", type=int, default=1000)
    ap.add_argument("--batch-size", type=int, default=256)
    ap.add_argument("--max-len", type=int, default=50)
    ap.add_argument("--config-json", default=None)
    ap.add_argument("--config-file", default=None,
                    help="path to a JSON file with the selected config")
    ap.add_argument("--resume", required=True, help="resume-state .pth path")
    ap.add_argument("--best", required=True, help="best-validation .pth path")
    ap.add_argument("--out", required=True)
    ap.add_argument("--final", action="store_true")
    args = ap.parse_args()

    if args.config_file:
        selected = json.loads(pathlib.Path(args.config_file).read_text(encoding="utf-8"))
    else:
        selected = json.loads(args.config_json)
    resume = pathlib.Path(args.resume)
    best = pathlib.Path(args.best)
    resume.parent.mkdir(parents=True, exist_ok=True)

    torch_mod = __import__("torch")
    from recbole.data import create_dataset, data_preparation
    from recbole.utils import get_model, get_trainer, init_seed

    cfg = build_config(args.dataset, args.model, args.chunk_end,
                       args.patience, selected, args.seed,
                       batch_size=args.batch_size, max_len=args.max_len)
    init_seed(cfg["seed"], True)
    dataset = create_dataset(cfg)
    tr, va, te = data_preparation(cfg, dataset)
    model = get_model(cfg["model"])(cfg, tr._dataset).to(cfg["device"])
    trainer = get_trainer(cfg["MODEL_TYPE"], cfg["model"])(cfg, model)
    trainer.eval_collector.data_collect(tr)

    if resume.exists():
        trainer.resume_checkpoint(resume)
        print(f"resumed from epoch {trainer.start_epoch}", flush=True)
    else:
        trainer.saved_model_file = str(best)

    # RecBole saves the best-validation model to `best`; our resume state is
    # written separately at the end of the chunk.
    trainer.saved_model_file = str(best)

    t0 = time.time()

    def _log(ep, vs):
        print(f"  {args.model} s{args.seed} epoch {ep} valid={vs:.4f} "
              f"({time.time() - t0:.0f}s)", flush=True)

    best_valid, best_result = trainer.fit(
        tr, va, verbose=False, show_progress=False, callback_fn=_log)

    # Save training state for the next chunk (overwrite resume file).
    trainer._save_checkpoint(args.chunk_end - 1, verbose=False,
                             saved_model_file=str(resume))

    payload = {"dataset": args.dataset, "model": args.model, "seed": args.seed,
               "config": selected, "chunk_end": args.chunk_end,
               "best_valid": float(best_valid),
               "chunk_seconds": round(time.time() - t0, 1)}
    pathlib.Path(args.out + ".chunk.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8")

    if args.final:
        ck = torch_mod.load(best, map_location=cfg["device"])
        model.load_state_dict(ck["state_dict"])
        if ck.get("other_parameter"):
            model.load_other_parameter(ck["other_parameter"])
        model.eval()
        res = trainer.evaluate(te, load_best_model=False, show_progress=False)
        res = {k: float(v) for k, v in res.items()
               if isinstance(v, (int, float, np.floating))}
        scores, gt, pop = _extract(model, te, cfg["device"], dataset, tr, cfg)
        SCORES.mkdir(exist_ok=True)
        np.savez_compressed(SCORES / f"{args.dataset}_{args.model}_s{args.seed}_k{K}.npz",
                            scores=scores.astype(np.float32), gt=gt, pop=pop,
                            n_items=dataset.item_num, train_s=0.0)
        payload["test_result"] = res
        pathlib.Path(args.out).write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"FINAL seed {args.seed}: NDCG@10={res['ndcg@10']:.4f} "
              f"HR@10={res['recall@10']:.4f}", flush=True)
        print(f"results -> {args.out}", flush=True)


if __name__ == "__main__":
    main()
