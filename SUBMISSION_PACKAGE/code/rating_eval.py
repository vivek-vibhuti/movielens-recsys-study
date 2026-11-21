"""
Secondary explicit-feedback track: rating prediction with MAE / RMSE.

Why this exists
---------------
The main study is implicit feedback (ratings >= 4, full-sort ranking, HR/NDCG/
MRR + coverage/popularity). MAE and RMSE are *rating-prediction* metrics and
cannot be computed from a binary implicit matrix, so they are reported as a
clearly separated secondary experiment:

  * feedback: ALL ratings 1..5 (not thresholded)
  * split: the SAME per-user temporal leave-one-out as the main study
           (last interaction = test, second-last = validation, rest = train);
           ties broken by item id
  * users with fewer than 2 interactions are skipped (cannot form val+test)
  * hyper-parameters (MF rank, regularisation, epochs) selected on VALIDATION
    only; the test split is evaluated ONCE for the selected configuration

Models: GlobalMean, UserMean, ItemMean, regularised BiasedBaseline, and
biased matrix factorisation trained with mini-batch SGD.

Outputs: rating_results.json, rating_results.txt
"""
import argparse
import json
import pathlib
import time

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent
DATA = BASE / "data"

FILES = {
    "100k": DATA / "ml-100k" / "u.data",       # user | item | rating | timestamp (tabs)
    "1m": DATA / "ml-1m" / "ratings.dat",      # user::item::rating::timestamp
}


def load_rows(name):
    p = FILES[name]
    rows = []
    if name == "100k":
        with p.open(encoding="latin-1") as f:
            for line in f:
                if not line.strip():
                    continue
                u, i, r, t = line.split("\t")[:4]
                rows.append((int(u), int(i), float(r), int(t)))
    else:
        with p.open(encoding="latin-1") as f:
            for line in f:
                if not line.strip():
                    continue
                u, i, r, t = line.split("::")[:4]
                rows.append((int(u), int(i), float(r), int(t)))
    return rows


def temporal_split(rows):
    """Per-user temporal leave-one-out. Returns dicts of arrays."""
    users = {}
    for u, i, r, t in rows:
        users.setdefault(u, []).append((t, i, r))
    out = {"train": [], "valid": [], "test": []}
    skipped = 0
    for u, items in users.items():
        items.sort(key=lambda x: (x[0], x[1]))   # timestamp, then item id (ties)
        if len(items) < 2:
            skipped += 1
            continue
        test_t, test_i, test_r = items[-1]
        val_t, val_i, val_r = items[-2]
        for t, i, r in items[:-2]:
            out["train"].append((u, i, r))
        out["valid"].append((u, val_i, val_r))
        out["test"].append((u, test_i, test_r))
    for k in out:
        a = np.asarray(out[k], dtype=np.float64).reshape(-1, 3)
        out[k] = {"u": a[:, 0].astype(np.int64),
                  "i": a[:, 1].astype(np.int64),
                  "r": a[:, 2]}
    out["skipped_users"] = skipped
    return out


class RatingData:
    def __init__(self, split):
        self.split = split
        self.n_users = int(max(split["train"]["u"].max(),
                               split["valid"]["u"].max(),
                               split["test"]["u"].max())) + 1
        self.n_items = int(max(split["train"]["i"].max(),
                               split["valid"]["i"].max(),
                               split["test"]["i"].max())) + 1

    def stats(self, part):
        d = self.split[part]
        return d["u"], d["i"], d["r"]

    def means(self, u, i, r):
        mu = float(r.mean())
        usum = np.bincount(u, weights=r, minlength=self.n_users)
        ucnt = np.bincount(u, minlength=self.n_users)
        isum = np.bincount(i, weights=r, minlength=self.n_items)
        icnt = np.bincount(i, minlength=self.n_items)
        bu = np.divide(usum, ucnt, out=np.full_like(usum, mu), where=ucnt > 0) - mu
        bi = np.divide(isum, icnt, out=np.full_like(isum, mu), where=icnt > 0) - mu
        return mu, bu, bi, ucnt, icnt


def predict_baseline(kind, data, u, i):
    tr_u, tr_i, tr_r = data.stats("train")
    mu, bu, bi, ucnt, icnt = data.means(tr_u, tr_i, tr_r)
    if kind == "GlobalMean":
        return np.full(u.shape, mu)
    if kind == "UserMean":
        return mu + bu[u]
    if kind == "ItemMean":
        return mu + bi[i]
    if kind == "BiasedBaseline":
        return mu + bu[u] + bi[i]
    raise ValueError(kind)


def fit_mf(data, k, reg, epochs=40, batch=4096, lr=0.01, patience=5, seed=0,
           verbose=False):
    """Biased MF with mini-batch SGD; returns (P, Q, mu, bu, bi, best_epoch)."""
    rng = np.random.default_rng(seed)
    tr_u, tr_i, tr_r = data.stats("train")
    va_u, va_i, va_r = data.stats("valid")
    mu, bu, bi, _, _ = data.means(tr_u, tr_i, tr_r)
    P = rng.normal(0, 0.05, (data.n_users, k))
    Q = rng.normal(0, 0.05, (data.n_items, k))
    best_rmse, best_state, best_epoch, wait = np.inf, None, -1, 0
    for ep in range(epochs):
        idx = rng.permutation(len(tr_r))
        for s in range(0, len(idx), batch):
            b = idx[s:s + batch]
            uu, ii, rr = tr_u[b], tr_i[b], tr_r[b]
            pu, qi = P[uu], Q[ii]
            pred = mu + bu[uu] + bi[ii] + np.einsum("ij,ij->i", pu, qi)
            err = rr - pred
            np.add.at(P, uu, lr * (err[:, None] * qi - reg * pu))
            np.add.at(Q, ii, lr * (err[:, None] * pu - reg * qi))
            np.add.at(bu, uu, lr * (err - reg * bu[uu]))
            np.add.at(bi, ii, lr * (err - reg * bi[ii]))
        vp = mu + bu[va_u] + bi[va_i] + np.einsum("ij,ij->i", P[va_u], Q[va_i])
        rmse = float(np.sqrt(np.mean((vp - va_r) ** 2)))
        if verbose:
            print(f"    epoch {ep:>2} valid RMSE={rmse:.4f}")
        if rmse < best_rmse - 1e-5:
            best_rmse = rmse
            best_state = (P.copy(), Q.copy(), bu.copy(), bi.copy())
            best_epoch = ep
            wait = 0
        else:
            wait += 1
            if wait >= patience:
                break
    P, Q, bu, bi = best_state
    return P, Q, mu, bu, bi, best_epoch, best_rmse


def predict_mf(model, u, i):
    P, Q, mu, bu, bi = model[:5]
    return mu + bu[u] + bi[i] + np.einsum("ij,ij->i", P[u], Q[i])


def metrics(pred, r):
    e = pred - r
    return {"MAE": float(np.mean(np.abs(e))), "RMSE": float(np.sqrt(np.mean(e ** 2)))}


def run_dataset(name):
    rows = load_rows(name)
    split = temporal_split(rows)
    data = RatingData(split)
    tr_u, tr_i, tr_r = data.stats("train")
    va_u, va_i, va_r = data.stats("valid")
    te_u, te_i, te_r = data.stats("test")
    print(f"\n{'='*80}\nML-{name}: {len(rows)} ratings, "
          f"{data.n_users-1} users, {data.n_items-1} items, "
          f"train/val/test = {len(tr_r)}/{len(va_r)}/{len(te_r)} "
          f"(skipped {split['skipped_users']} users)\n{'='*80}", flush=True)

    results = {
        "dataset": f"ML-{name}",
        "n_users": data.n_users - 1, "n_items": data.n_items - 1,
        "n_train": int(len(tr_r)), "n_valid": int(len(va_r)),
        "n_test": int(len(te_r)), "skipped_users": split["skipped_users"],
        "models": {},
    }

    # Baselines: no hyper-parameters, fit on train, evaluate test once.
    for kind in ("GlobalMean", "UserMean", "ItemMean", "BiasedBaseline"):
        pred = predict_baseline(kind, data, te_u, te_i)
        m = metrics(pred, te_r)
        results["models"][kind] = {"test": m, "selected": {}}
        print(f"  {kind:<16} test MAE={m['MAE']:.4f} RMSE={m['RMSE']:.4f}", flush=True)

    # MF: small validation-only grid.
    best = None
    for k in (8, 16, 32):
        for reg in (0.02, 0.05, 0.1):
            model = fit_mf(data, k, reg, seed=2026)
            vp = predict_mf(model, va_u, va_i)
            vm = metrics(vp, va_r)
            print(f"    MF k={k:<3} reg={reg:<5} valid MAE={vm['MAE']:.4f} "
                  f"RMSE={vm['RMSE']:.4f} (best ep {model[5]})", flush=True)
            if best is None or vm["RMSE"] < best[0]["RMSE"]:
                best = (vm, k, reg, model)
    vm, k, reg, _ = best
    # Refit the selected config from scratch for the test evaluation (touched once).
    model = fit_mf(data, k, reg, seed=2026)
    tm = metrics(predict_mf(model, te_u, te_i), te_r)
    results["models"]["BiasedMF"] = {
        "selected": {"rank": k, "reg": reg, "epochs_best": int(model[5])},
        "valid": vm, "test": tm,
    }
    print(f"  BiasedMF (k={k}, reg={reg}) valid RMSE={vm['RMSE']:.4f} -> "
          f"test MAE={tm['MAE']:.4f} RMSE={tm['RMSE']:.4f}", flush=True)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", default="100k,1m")
    ap.add_argument("--out", default="rating_results.json")
    args = ap.parse_args()

    t0 = time.time()
    all_res = {}
    for name in args.datasets.split(","):
        all_res[name.strip()] = run_dataset(name.strip())

    out = BASE / args.out
    out.write_text(json.dumps(all_res, indent=2), encoding="utf-8")

    lines = []
    for name, res in all_res.items():
        for model, r in res["models"].items():
            t = r["test"]
            sel = ", ".join(f"{k}={v}" for k, v in r["selected"].items())
            lines.append(f"{res['dataset']}\t{model}\ttest_MAE={t['MAE']:.4f}\t"
                         f"test_RMSE={t['RMSE']:.4f}\t{sel}")
    (BASE / "rating_results.txt").write_text("\n".join(lines), encoding="utf-8")

    print(f"\n{'='*80}\nRATING-PREDICTION SUMMARY (test, all ratings 1-5)\n{'='*80}")
    for line in lines:
        print("  " + line.replace("\t", "  "))
    print(f"\nresults -> {out}  ({time.time()-t0:.1f}s)")


if __name__ == "__main__":
    main()
