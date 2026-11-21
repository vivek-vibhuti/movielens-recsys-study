"""
MAE / RMSE for the five algorithms required by the project template
(Popularity, User-KNN, Item-KNN, SVD, Hybrid) on the explicit-rating track.

Protocol: all ratings 1-5, same per-user temporal leave-one-out as the main
study (last = test, second-last = validation, rest = train). Hyperparameters
(k, rank, reg, mixing weight) are selected on VALIDATION only; test once.

ML-100K is the headline dataset for this table (the template table is small and
classical). Output: rating_classical_results.json / .md
"""
import json
import pathlib

import numpy as np

from rating_eval import load_rows, temporal_split, metrics, fit_mf, predict_mf

BASE = pathlib.Path(__file__).resolve().parent


class Data:
    def __init__(self, split, n_users, n_items):
        self.split = split
        self.n_users, self.n_items = n_users, n_items
        self.R = np.zeros((n_users, n_items), dtype=np.float64)
        self.M = np.zeros((n_users, n_items), dtype=bool)
        u, i, r = self.arrays("train")
        self.R[u, i] = r
        self.M[u, i] = True
        self.global_mean = float(r.mean())
        self.user_mean = np.divide(self.R.sum(1), self.M.sum(1),
                                   out=np.full(n_users, self.global_mean),
                                   where=self.M.sum(1) > 0)
        self.item_mean = np.divide(self.R.sum(0), self.M.sum(0),
                                   out=np.full(n_items, self.global_mean),
                                   where=self.M.sum(0) > 0)
        self.centered = np.where(self.M, self.R - self.user_mean[:, None], 0.0)

    def arrays(self, part):
        d = self.split[part]
        return d["u"], d["i"], d["r"]


def cosine_sim(X, shrink=10.0):
    norms = np.sqrt((X * X).sum(1))
    norms[norms == 0] = 1.0
    xn = X / norms[:, None]
    sim = xn @ xn.T
    if shrink:
        co = (X != 0).astype(np.float64) @ (X != 0).astype(np.float64).T
        sim *= co / (co + shrink)
    np.fill_diagonal(sim, 0.0)
    return sim


def topk(sim, k):
    if k <= 0 or k >= sim.shape[1]:
        return sim
    out = np.zeros_like(sim)
    idx = np.argpartition(-sim, k, axis=1)[:, k:]
    np.put_along_axis(out, idx, 0.0, axis=1)
    keep = np.ones_like(sim, dtype=bool)
    np.put_along_axis(keep, idx, False, axis=1)
    out = sim * keep
    return out


def predict_knn_fast(data, sim, u, i, user_based=True, k=50):
    """Vectorised version of predict_knn (one pass per test pair)."""
    S = topk(sim, k)
    C = data.centered if user_based else data.centered.T
    base = data.user_mean if user_based else data.item_mean
    out = np.empty(len(u), dtype=np.float64)
    for n, (a, b) in enumerate(zip(u, i)):
        s = S[a] if user_based else S[b]
        col = C[:, b] if user_based else C[:, a]
        w = s[s != 0]
        if w.size == 0:
            out[n] = base[a if user_based else b]
            continue
        idx = np.nonzero(s)[0]
        num = float(w @ col[idx])
        den = float(np.abs(w).sum())
        base_idx = a if user_based else b
        out[n] = base[base_idx] + (num / den if den > 1e-12 else 0.0)
    return out


def main():
    rows = load_rows("100k")
    split = temporal_split(rows)
    n_users = max(split["train"]["u"].max(), split["valid"]["u"].max(),
                  split["test"]["u"].max()) + 1
    n_items = max(split["train"]["i"].max(), split["valid"]["i"].max(),
                  split["test"]["i"].max()) + 1
    data = Data(split, n_users, n_items)
    vu, vi, vr = data.arrays("valid")
    tu, ti, tr = data.arrays("test")

    results = {
        "dataset": "ML-100K",
        "protocol": "all ratings 1-5, per-user temporal leave-one-out, validation-only tuning",
        "models": {},
    }

    def add(name, pred):
        vm = metrics(pred(vu, vi), vr)
        tm = metrics(pred(tu, ti), tr)
        results["models"][name] = {"valid": vm, "test": tm}
        print(f"  {name:<12} valid RMSE={vm['RMSE']:.4f} -> "
              f"test MAE={tm['MAE']:.4f} RMSE={tm['RMSE']:.4f}", flush=True)

    # Popularity: non-personalised global-mean predictor
    add("Popularity", lambda u, i: np.full(len(u), data.global_mean))

    # UserKNN / ItemKNN: tune k on validation
    usim = cosine_sim(data.centered)
    isim = cosine_sim(data.centered.T)
    best_k, best_v = None, np.inf
    for k in (20, 50, 100, 200):
        p = predict_knn_fast(data, usim, vu, vi, True, k)
        v = metrics(p, vr)["RMSE"]
        if v < best_v:
            best_v, best_k = v, k
    results["models"]["UserKNN"] = {
        "selected": {"k": best_k},
        "valid": {"RMSE": best_v},
        "test": metrics(predict_knn_fast(data, usim, tu, ti, True, best_k), tr)}
    print(f"  UserKNN      k={best_k} valid RMSE={best_v:.4f} -> test "
          f"MAE={results['models']['UserKNN']['test']['MAE']:.4f} "
          f"RMSE={results['models']['UserKNN']['test']['RMSE']:.4f}", flush=True)

    best_ik, best_iv = None, np.inf
    for k in (20, 50, 100, 200):
        p = predict_knn_fast(data, isim, vu, vi, False, k)
        v = metrics(p, vr)["RMSE"]
        if v < best_iv:
            best_iv, best_ik = v, k
    up = predict_knn_fast(data, usim, tu, ti, True, best_k)
    ip = predict_knn_fast(data, isim, tu, ti, False, best_ik)
    results["models"]["ItemKNN"] = {
        "selected": {"k": best_ik},
        "valid": {"RMSE": best_iv},
        "test": metrics(ip, tr)}
    print(f"  ItemKNN      k={best_ik} valid RMSE={best_iv:.4f} -> test "
          f"MAE={results['models']['ItemKNN']['test']['MAE']:.4f} "
          f"RMSE={results['models']['ItemKNN']['test']['RMSE']:.4f}", flush=True)

    # SVD: biased MF with rank/reg selected on validation
    from rating_eval import RatingData
    rd = RatingData(split)
    best = None
    for k in (8, 16, 32):
        for reg in (0.02, 0.05, 0.1):
            model = fit_mf(rd, k, reg, seed=2026)
            v = metrics(predict_mf(model, vu, vi), vr)["RMSE"]
            if best is None or v < best[0]:
                best = (v, k, reg)
    _, svd_k, svd_reg = best
    model = fit_mf(rd, svd_k, svd_reg, seed=2026)
    sp = predict_mf(model, tu, ti)
    results["models"]["SVD"] = {
        "selected": {"rank": svd_k, "reg": svd_reg},
        "valid": {"RMSE": best[0]},
        "test": metrics(sp, tr)}
    print(f"  SVD          k={svd_k} reg={svd_reg} valid RMSE={best[0]:.4f} -> test "
          f"MAE={results['models']['SVD']['test']['MAE']:.4f} "
          f"RMSE={results['models']['SVD']['test']['RMSE']:.4f}", flush=True)

    # Hybrid: validation-selected blend of the three prediction vectors
    best_a, best_hv = None, np.inf
    for a in (0.0, 0.25, 0.5, 0.75, 1.0):
        # weights: UserKNN, ItemKNN, SVD
        vup = predict_knn_fast(data, usim, vu, vi, True, best_k)
        vip = predict_knn_fast(data, isim, vu, vi, False, best_ik)
        vsp = predict_mf(model, vu, vi)
        blend = a * vup + (1 - a) * (0.5 * vip + 0.5 * vsp)
        v = metrics(blend, vr)["RMSE"]
        if v < best_hv:
            best_hv, best_a = v, a
    hp = best_a * up + (1 - best_a) * (0.5 * ip + 0.5 * sp)
    results["models"]["Hybrid"] = {
        "selected": {"alpha": best_a},
        "valid": {"RMSE": best_hv},
        "test": metrics(hp, tr)}
    print(f"  Hybrid       alpha={best_a} valid RMSE={best_hv:.4f} -> test "
          f"MAE={results['models']['Hybrid']['test']['MAE']:.4f} "
          f"RMSE={results['models']['Hybrid']['test']['RMSE']:.4f}", flush=True)

    (BASE / "rating_classical_results.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8")
    lines = ["| Algorithm | MAE | RMSE |",
             "|---|---:|---:|"]
    for name in ("Popularity", "UserKNN", "ItemKNN", "SVD", "Hybrid"):
        t = results["models"][name]["test"]
        lines.append(f"| {name} | {t['MAE']:.4f} | {t['RMSE']:.4f} |")
    (BASE / "rating_classical_results.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n" + "\n".join(lines))


if __name__ == "__main__":
    main()
