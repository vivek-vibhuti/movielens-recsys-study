"""
End-to-end recommender-system experiment.

Goal: validate that the research playbook actually produces a working
recommender. We compare three methods on MovieLens-100K and MovieLens-1M:

    1. Popularity        (trivial baseline)
    2. ItemKNN           (item-item cosine, classic CF)
    3. ALS (implicit)    (Hu et al. 2008 - confidence-weighted matrix factorization)

Protocol: per-user temporal leave-one-out.
    train  = all but the two most recent items
    val    = second most recent item   (used only for hyperparameter tuning)
    test   = most recent item          (used only for the final report)

Metrics: HR@10, NDCG@10, MRR@10, catalog coverage.
"""
import argparse
import pathlib
import zipfile

import numpy as np
import scipy.sparse as sp

BASE = pathlib.Path(__file__).resolve().parent
DATA = BASE / "data"


# --------------------------------------------------------------------------- #
# Data loading
# --------------------------------------------------------------------------- #
def _extract(zip_name: str) -> pathlib.Path:
    zpath = DATA / zip_name
    if not zpath.exists():
        raise FileNotFoundError(zpath)
    with zipfile.ZipFile(zpath) as z:
        z.extractall(DATA)
    return DATA / zip_name.replace(".zip", "")


def load_ml100k() -> list[tuple[int, int, float, int]]:
    root = _extract("ml-100k.zip")
    rows = []
    with open(root / "u.data", encoding="latin-1") as f:
        for line in f:
            u, i, r, t = line.strip().split("\t")
            rows.append((int(u), int(i), float(r), int(t)))
    return rows


def load_ml1m() -> list[tuple[int, int, float, int]]:
    root = _extract("ml-1m.zip")
    rows = []
    with open(root / "ratings.dat", encoding="latin-1") as f:
        for line in f:
            u, i, r, t = line.strip().split("::")
            rows.append((int(u), int(i), float(r), int(t)))
    return rows


def build_index(rows):
    users = sorted({r[0] for r in rows})
    items = sorted({r[1] for r in rows})
    umap = {u: k for k, u in enumerate(users)}
    imap = {i: k for k, i in enumerate(items)}
    data = [(umap[u], imap[i], r, t) for u, i, r, t in rows]
    return data, len(users), len(items)


def temporal_split(data, n_users):
    """Per-user temporal split -> train / val / test item lists."""
    by_user = [[] for _ in range(n_users)]
    for u, i, _r, t in data:
        by_user[u].append((t, i))
    train = [[] for _ in range(n_users)]
    val = [[] for _ in range(n_users)]
    test = [[] for _ in range(n_users)]
    for u in range(n_users):
        seq = sorted(by_user[u])
        if len(seq) < 2:
            train[u] = [i for _, i in seq]
            continue
        test[u] = [seq[-1][1]]
        if len(seq) >= 3:
            val[u] = [seq[-2][1]]
            train[u] = [i for _, i in seq[:-2]]
        else:
            train[u] = [i for _, i in seq[:-1]]
    return train, val, test


def to_sparse(item_lists, n_users, n_items, binary=True):
    rows, cols = [], []
    for u, its in enumerate(item_lists):
        for i in its:
            rows.append(u)
            cols.append(i)
    vals = np.ones(len(rows), dtype=np.float32)
    return sp.csr_matrix((vals, (rows, cols)), shape=(n_users, n_items))


# --------------------------------------------------------------------------- #
# Models
# --------------------------------------------------------------------------- #
class Popularity:
    name = "Popularity"

    def fit(self, R):
        self.scores = np.asarray(R.sum(axis=0)).ravel().astype(np.float64)
        return self

    def rank_scores(self, R, n_users, n_items):
        return np.tile(self.scores, (n_users, 1))


class ItemKNN:
    name = "ItemKNN"

    def __init__(self, k=50, shrink=10.0):
        self.k = k
        self.shrink = shrink

    def fit(self, R):
        X = R.astype(np.float32)
        norms = np.sqrt(X.multiply(X).sum(axis=0)).A.ravel()
        norms[norms == 0] = 1.0
        Xn = X.multiply(1.0 / norms).tocsr()
        sim = (Xn.T @ Xn).toarray().astype(np.float64)
        np.fill_diagonal(sim, 0.0)
        # shrink: penalise low-co-occurrence pairs
        co = (R.T @ R).toarray().astype(np.float64)
        sim *= co / (co + self.shrink)
        # keep top-k neighbours per item
        if self.k > 0:
            idx = np.argpartition(-sim, self.k, axis=1)[:, self.k:]
            for r, cols in enumerate(idx):
                sim[r, cols] = 0.0
        self.sim = sim
        return self

    def rank_scores(self, R, n_users, n_items):
        return np.asarray(R @ self.sim)


class ALS:
    """Confidence-weighted alternating least squares (Hu et al., ICDM 2008)."""

    name = "ALS"

    def __init__(self, k=64, alpha=40.0, reg=0.1, epochs=15, seed=0):
        self.k = k
        self.alpha = alpha
        self.reg = reg
        self.epochs = epochs
        self.rng = np.random.default_rng(seed)

    def fit(self, R):
        R = R.tocsr()
        n_users, n_items = R.shape
        k, a, reg = self.k, self.alpha, self.reg
        X = self.rng.normal(0, 0.01, (n_users, k))
        Y = self.rng.normal(0, 0.01, (n_items, k))

        user_items = [R.indices[R.indptr[u]:R.indptr[u + 1]] for u in range(n_users)]
        # build item -> users efficiently from CSC
        Rc = R.tocsc()
        item_users = [Rc.indices[Rc.indptr[i]:Rc.indptr[i + 1]] for i in range(n_items)]

        I = np.eye(k)
        for _ in range(self.epochs):
            # update Y given X
            XtX = X.T @ X
            for i in range(n_items):
                idx = item_users[i]
                if idx.size == 0:
                    Y[i] = 0.0
                    continue
                Xu = X[idx]
                A = XtX + a * (Xu.T @ Xu) + reg * I
                b = (1.0 + a) * Xu.sum(axis=0)
                # WEBAPP COPY: numpy's LAPACK solve is pathologically slow on
                # this machine; scipy's is ~500x faster.
                from scipy.linalg import solve as _sp_solve
                Y[i] = _sp_solve(A, b, assume_a="pos")
            # update X given Y
            YtY = Y.T @ Y
            for u in range(n_users):
                idx = user_items[u]
                if idx.size == 0:
                    X[u] = 0.0
                    continue
                Yi = Y[idx]
                A = YtY + a * (Yi.T @ Yi) + reg * I
                b = (1.0 + a) * Yi.sum(axis=0)
                # WEBAPP COPY: see note above on numpy vs scipy solve speed.
                from scipy.linalg import solve as _sp_solve
                X[u] = _sp_solve(A, b, assume_a="pos")
        self.X, self.Y = X, Y
        return self

    def rank_scores(self, R, n_users, n_items):
        out = np.empty((n_users, n_items), dtype=np.float32)
        step = max(1, 2_000_000 // n_items)
        for s in range(0, n_users, step):
            e = min(n_users, s + step)
            out[s:e] = self.X[s:e] @ self.Y.T
        return out


class UserKNN:
    """User-user cosine similarity with shrinkage, then a weighted vote."""

    name = "UserKNN"

    def __init__(self, k=50, shrink=10.0):
        self.k = k
        self.shrink = shrink

    def fit(self, R):
        X = R.astype(np.float32)
        norms = np.sqrt(np.asarray(X.multiply(X).sum(axis=1)).ravel())
        norms[norms == 0] = 1.0
        Xn = X.multiply(1.0 / norms[:, None]).tocsr()
        sim = np.asarray((Xn @ Xn.T).todense(), dtype=np.float64)
        np.fill_diagonal(sim, 0.0)
        co = np.asarray((R @ R.T).todense(), dtype=np.float64)
        sim *= co / (co + self.shrink)
        if self.k > 0 and self.k < sim.shape[1]:
            idx = np.argpartition(-sim, self.k, axis=1)[:, self.k:]
            np.put_along_axis(sim, idx, 0.0, axis=1)
        self.sim = sim
        return self

    def rank_scores(self, R, n_users, n_items):
        out = np.empty((n_users, n_items), dtype=np.float32)
        step = max(1, 2_000_000 // max(1, n_items))
        for s in range(0, n_users, step):
            e = min(n_users, s + step)
            out[s:e] = self.sim[s:e] @ R
        return out


class SVDCF:
    """PureSVD (Cremonesi et al., RecSys 2010): truncated SVD of the
    binary user-item matrix, scored by reconstruction."""

    name = "SVD"

    def __init__(self, k=64, seed=0):
        self.k = k
        self.seed = seed

    def fit(self, R):
        from scipy.sparse.linalg import svds

        k = min(self.k, min(R.shape) - 1)
        # WEBAPP COPY: newer numpy rejects the RandomState that scipy builds
        # from an int seed, so we pass an explicit deterministic start vector.
        v0 = np.random.default_rng(self.seed).standard_normal(min(R.shape))
        U, s, Vt = svds(R.astype(np.float64), k=k, v0=v0)
        order = np.argsort(-s)
        U, s, Vt = U[:, order], s[order], Vt[order]
        self.U = (U * s).astype(np.float32)   # (n_users, k)
        self.V = Vt.T.astype(np.float32)      # (n_items, k)
        self.k_used = k
        return self

    def rank_scores(self, R, n_users, n_items):
        out = np.empty((n_users, n_items), dtype=np.float32)
        step = max(1, 2_000_000 // max(1, n_items))
        for s in range(0, n_users, step):
            e = min(n_users, s + step)
            out[s:e] = self.U[s:e] @ self.V.T
        return out


class Hybrid:
    """Score-level hybrid: per-user z-normalised ItemKNN + SVD, mixed by
    `alpha`. alpha=1 is pure ItemKNN, alpha=0 is pure SVD."""

    name = "Hybrid"

    def __init__(self, alpha=0.5, knn_k=100, svd_k=64, shrink=10.0, svd_seed=0):
        self.alpha = alpha
        self.knn = ItemKNN(k=knn_k, shrink=shrink)
        self.svd = SVDCF(k=svd_k, seed=svd_seed)

    def fit(self, R):
        self.knn.fit(R)
        self.svd.fit(R)
        return self

    @staticmethod
    def _z(scores):
        mu = scores.mean(axis=1, keepdims=True)
        sd = scores.std(axis=1, keepdims=True)
        sd[sd == 0] = 1.0
        return (scores - mu) / sd

    def rank_scores(self, R, n_users, n_items):
        a = self._z(np.asarray(self.knn.rank_scores(R, n_users, n_items),
                               dtype=np.float64))
        b = self._z(np.asarray(self.svd.rank_scores(R, n_users, n_items),
                               dtype=np.float64))
        return (self.alpha * a + (1.0 - self.alpha) * b).astype(np.float32)


# --------------------------------------------------------------------------- #
# Evaluation
# --------------------------------------------------------------------------- #
def evaluate(scores, train_lists, eval_lists, k=10, pop_counts=None, tail_ratio=0.2):
    """scores: (n_users, n_items). eval_lists: held-out item per user.

    Beyond-accuracy metrics follow RecBole's definitions so the hand-written
    baselines are directly comparable to the RecBole models:
      AveragePopularity@K = mean train-interaction count of recommended items
      TailPercentage@K    = share of recommended items among the bottom
                            `tail_ratio` of items by train frequency
    """
    n_users, n_items = scores.shape
    hits, ndcgs, mrrs = [], [], []
    covered = np.zeros(n_items, dtype=bool)
    topk_global = np.zeros(n_items, dtype=np.int64)
    for u in range(n_users):
        gt = eval_lists[u]
        if not gt:
            continue
        s = scores[u].copy()
        for i in train_lists[u]:
            s[i] = -np.inf
        top = np.argpartition(-s, k)[:k]
        top = top[np.argsort(-s[top])]
        covered[top] = True
        topk_global[top] += 1
        gt = gt[0]
        rank = np.where(top == gt)[0]
        if rank.size:
            r = int(rank[0]) + 1
            hits.append(1.0)
            ndcgs.append(1.0 / np.log2(r + 1))
            mrrs.append(1.0 / r)
        else:
            hits.append(0.0)
            ndcgs.append(0.0)
            mrrs.append(0.0)
    n = len(hits)

    out = {
        "HR@10": float(np.mean(hits)) if n else 0.0,
        # With a single held-out item per user, Precision@10 = HR@10 / 10.
        # Computed explicitly here so it is available as its own metric.
        "Precision@10": float(np.sum(hits) / (n * k)) if n else 0.0,
        "NDCG@10": float(np.mean(ndcgs)) if n else 0.0,
        "MRR@10": float(np.mean(mrrs)) if n else 0.0,
        "Coverage": float(covered.mean()),
        "n_users_eval": n,
    }

    if pop_counts is not None:
        pop = np.asarray(pop_counts, dtype=np.float64)
        total_slots = float(topk_global.sum()) or 1.0
        out["AveragePopularity@10"] = float((pop * topk_global).sum() / total_slots)
        cut = max(int(n_items * tail_ratio), 1)
        tail = np.zeros(n_items, dtype=bool)
        tail[np.argsort(pop)[:cut]] = True
        out["TailPercentage@10"] = float((tail * topk_global).sum() / total_slots)
    return out


def fit_and_score(model, Rtr, n_users, n_items):
    model.fit(Rtr)
    return model.rank_scores(Rtr, n_users, n_items)


def run_dataset(rows, label, knn_grid, als_grid, k=10, refit=False, seed=0,
                svd_grid=(16, 32, 64, 128), hybrid_grid=(0.0, 0.25, 0.5, 0.75, 1.0)):
    data, n_users, n_items = build_index(rows)
    train, val, test = temporal_split(data, n_users)
    Rtr = to_sparse(train, n_users, n_items)
    # popularity counts from the *train* split, matching RecBole's definition
    pop_counts = np.bincount(
        np.concatenate([np.asarray(t, dtype=np.int64) for t in train if t]) if any(train) else [],
        minlength=n_items).astype(np.float64)

    # Optional refit protocol: tune on train -> valid, then refit the selected
    # configuration on train+valid and evaluate on test with train+valid masked.
    # This gives non-sequential models the same information that sequential
    # models receive through their input sequence (which includes the valid item).
    if refit:
        trainval = [list(train[u]) + list(val[u]) for u in range(n_users)]
        Rfit = to_sparse(trainval, n_users, n_items)
        hist = trainval
    else:
        Rfit = Rtr
        hist = train

    print(f"\n=== {label}: {n_users} users, {n_items} items, "
          f"{Rtr.nnz} train interactions, density={Rtr.nnz/(n_users*n_items):.5f} "
          f"(refit={'train+valid' if refit else 'train'}) ===")

    results = {}

    # Popularity
    pop = Popularity()
    s = fit_and_score(pop, Rtr, n_users, n_items)
    s_fit = fit_and_score(pop, Rfit, n_users, n_items)
    results["Popularity"] = (evaluate(s, train, val, k, pop_counts),
                             evaluate(s_fit, hist, test, k, pop_counts))

    # ItemKNN - tune k on validation
    best = None
    for kk in knn_grid:
        sc = fit_and_score(ItemKNN(k=kk), Rtr, n_users, n_items)
        m = evaluate(sc, train, val, k, pop_counts)
        if best is None or m["NDCG@10"] > best[0]["NDCG@10"]:
            best = (m, kk)
    sc = fit_and_score(ItemKNN(k=best[1]), Rfit, n_users, n_items)
    results[f"ItemKNN(k={best[1]})"] = (best[0], evaluate(sc, hist, test, k, pop_counts))
    best_knn = best[1]

    # UserKNN - tune k on validation
    best = None
    for kk in knn_grid:
        sc = fit_and_score(UserKNN(k=kk), Rtr, n_users, n_items)
        m = evaluate(sc, train, val, k, pop_counts)
        if best is None or m["NDCG@10"] > best[0]["NDCG@10"]:
            best = (m, kk)
    sc = fit_and_score(UserKNN(k=best[1]), Rfit, n_users, n_items)
    results[f"UserKNN(k={best[1]})"] = (best[0], evaluate(sc, hist, test, k, pop_counts))

    # PureSVD - tune rank on validation
    best = None
    for kk in svd_grid:
        sc = fit_and_score(SVDCF(k=kk, seed=seed), Rtr, n_users, n_items)
        m = evaluate(sc, train, val, k, pop_counts)
        if best is None or m["NDCG@10"] > best[0]["NDCG@10"]:
            best = (m, kk)
    sc = fit_and_score(SVDCF(k=best[1], seed=seed), Rfit, n_users, n_items)
    results[f"SVD(k={best[1]})"] = (best[0], evaluate(sc, hist, test, k, pop_counts))
    best_svd = best[1]

    # Hybrid (ItemKNN + SVD) - tune the mixing weight on validation
    best = None
    for a in hybrid_grid:
        sc = fit_and_score(Hybrid(alpha=a, knn_k=best_knn, svd_k=best_svd,
                                  svd_seed=seed), Rtr, n_users, n_items)
        m = evaluate(sc, train, val, k, pop_counts)
        if best is None or m["NDCG@10"] > best[0]["NDCG@10"]:
            best = (m, a)
    sc = fit_and_score(Hybrid(alpha=best[1], knn_k=best_knn, svd_k=best_svd,
                              svd_seed=seed), Rfit, n_users, n_items)
    results[f"Hybrid(a={best[1]})"] = (best[0], evaluate(sc, hist, test, k, pop_counts))

    # ALS - tune on validation
    best = None
    for a in als_grid["alpha"]:
        for r in als_grid["reg"]:
            sc = fit_and_score(ALS(k=als_grid["k"], alpha=a, reg=r,
                                   epochs=als_grid["epochs"], seed=seed), Rtr, n_users, n_items)
            m = evaluate(sc, train, val, k, pop_counts)
            if best is None or m["NDCG@10"] > best[0]["NDCG@10"]:
                best = (m, a, r)
    sc = fit_and_score(ALS(k=als_grid["k"], alpha=best[1], reg=best[2],
                           epochs=als_grid["epochs"], seed=seed), Rfit, n_users, n_items)
    results[f"ALS(a={best[1]},r={best[2]})"] = (best[0], evaluate(sc, hist, test, k, pop_counts))

    return results


def print_table(all_results, k=10):
    print("\n" + "=" * 96)
    print(f"FINAL TEST RESULTS (k={k}, temporal leave-one-out)")
    print("=" * 96)
    hdr = (f"{'Dataset':<12} {'Model':<24} {'HR@10':>8} {'NDCG@10':>9} "
           f"{'Prec@10':>9} {'MRR@10':>8} {'Coverage':>9}")
    print(hdr)
    print("-" * 96)
    for label, res in all_results.items():
        for model, (_val, test) in res.items():
            print(f"{label:<12} {model:<24} {test['HR@10']:>8.4f} {test['NDCG@10']:>9.4f} "
                  f"{test['Precision@10']:>9.4f} {test['MRR@10']:>8.4f} {test['Coverage']:>9.4f}")
    print("=" * 96)


def plot_results(all_results, path):
    """Dependency-free grouped bar chart as SVG (matplotlib is unavailable here)."""
    datasets = list(all_results)
    # model *families* (strip tuned hyperparameters, which differ per dataset)
    families = [m.split("(")[0] for m in next(iter(all_results.values()))]
    colors = ["#0b5cad", "#e07b39", "#2e8b57", "#8e44ad", "#c0392b"]

    W, H = 980, 430
    m_left, m_top, m_bottom = 56, 46, 70
    panel_w = (W - m_left - 24) / 2
    panel_h = H - m_top - m_bottom
    metrics = ["HR@10", "NDCG@10"]

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'font-family="Segoe UI, Arial, sans-serif">',
             f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
             f'<text x="{W/2}" y="24" text-anchor="middle" font-size="15" '
             f'font-weight="600" fill="#0b3d66">Recommender benchmark - temporal leave-one-out (test)</text>']

    for pi, metric in enumerate(metrics):
        ox = m_left + pi * (panel_w + 24)
        vals = {}
        for ds in datasets:
            fam = {m.split("(")[0]: all_results[ds][m][1][metric] for m in all_results[ds]}
            vals[ds] = [fam[f] for f in families]
        vmax = max(max(v) for v in vals.values()) * 1.2 or 1.0
        base = m_top + panel_h
        # axes + gridlines
        for g in range(5):
            yv = vmax * g / 4
            y = base - panel_h * g / 4
            parts.append(f'<line x1="{ox}" y1="{y:.1f}" x2="{ox+panel_w}" y2="{y:.1f}" '
                         f'stroke="#e3e8ee" stroke-width="1"/>')
            parts.append(f'<text x="{ox-6}" y="{y+4:.1f}" text-anchor="end" '
                         f'font-size="10" fill="#666">{yv:.3f}</text>')
        n = len(families)
        gw = panel_w / n
        bw = gw * 0.7 / len(datasets)
        for mi, model in enumerate(families):
            for di, ds in enumerate(datasets):
                v = vals[ds][mi]
                h = panel_h * (v / vmax)
                x = ox + mi * gw + gw * 0.15 + di * bw
                y = base - h
                parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-2:.1f}" height="{h:.1f}" '
                             f'fill="{colors[di % len(colors)]}"/>')
                parts.append(f'<text x="{x+(bw-2)/2:.1f}" y="{y-3:.1f}" text-anchor="middle" '
                             f'font-size="8.5" fill="#333">{v:.3f}</text>')
            parts.append(f'<text x="{ox+mi*gw+gw/2:.1f}" y="{base+16}" text-anchor="middle" '
                         f'font-size="10.5" fill="#333">{model.split("(")[0]}</text>')
        parts.append(f'<text x="{ox+panel_w/2}" y="{m_top-14}" text-anchor="middle" '
                     f'font-size="13" font-weight="600" fill="#0b5cad">{metric}</text>')

    # legend
    lx = m_left
    for di, ds in enumerate(datasets):
        parts.append(f'<rect x="{lx}" y="{H-28}" width="12" height="12" fill="{colors[di % len(colors)]}"/>')
        parts.append(f'<text x="{lx+17}" y="{H-18}" font-size="11" fill="#333">{ds}</text>')
        lx += 110
    parts.append("</svg>")

    path.write_text("\n".join(parts), encoding="utf-8")
    print(f"chart saved -> {path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", default="100k,1m")
    ap.add_argument("--min-rating", type=float, default=4.0,
                    help="keep only interactions with rating >= this value "
                         "(standard implicit-feedback MovieLens protocol; "
                         "use 0 to keep every rating)")
    ap.add_argument("--refit", action="store_true",
                    help="refit the tuned models on train+valid before the "
                         "single test evaluation (gives non-sequential models "
                         "the same information sequential models receive)")
    ap.add_argument("--seed", type=int, default=0,
                    help="random seed for ALS/SVD initialisation (default 0)")
    ap.add_argument("--out-suffix", default="",
                    help="suffix for output filenames (e.g. '_s2027')")
    args = ap.parse_args()

    knn_grid = [20, 50, 100, 200]
    als_grid = {"k": 64, "alpha": [10.0, 40.0, 100.0], "reg": [0.05, 0.1, 0.5], "epochs": 12}

    def filt(rows):
        if args.min_rating <= 0:
            return rows
        return [r for r in rows if r[2] >= args.min_rating]

    tag = "" if args.min_rating <= 0 else f"_r{args.min_rating:g}"
    all_results = {}
    if "100k" in args.datasets:
        all_results["ML-100K"] = run_dataset(filt(load_ml100k()), "MovieLens-100K",
                                             knn_grid, als_grid, refit=args.refit,
                                             seed=args.seed)
    if "1m" in args.datasets:
        all_results["ML-1M"] = run_dataset(filt(load_ml1m()), "MovieLens-1M",
                                           knn_grid, als_grid, refit=args.refit,
                                           seed=args.seed)

    print_table(all_results)

    stem = "recsys_results" + tag + ("_refit" if args.refit else "") + args.out_suffix
    out = BASE / f"{stem}.txt"
    buf = []
    for label, res in all_results.items():
        for model, (val, test) in res.items():
            buf.append(f"{label}\t{model}\tval_NDCG@10={val['NDCG@10']:.4f}\t"
                       f"test_HR@10={test['HR@10']:.4f}\ttest_NDCG@10={test['NDCG@10']:.4f}\t"
                       f"test_Precision@10={test['Precision@10']:.4f}\t"
                       f"test_MRR@10={test['MRR@10']:.4f}\ttest_Coverage={test['Coverage']:.4f}\t"
                       f"test_AvgPop@10={test.get('AveragePopularity@10', 0.0):.2f}\t"
                       f"test_Tail%@10={test.get('TailPercentage@10', 0.0):.4f}")

    # keep rows for datasets that were not rerun in this invocation
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            if line.strip() and line.split("\t")[0] not in all_results:
                buf.append(line)

    out.write_text("\n".join(buf), encoding="utf-8")
    print(f"\nresults saved -> {out}")

    try:
        plot_results(all_results, BASE / f"{stem}.svg")
    except Exception as exc:  # plotting is best-effort
        print(f"chart skipped: {exc!r}")


if __name__ == "__main__":
    main()
