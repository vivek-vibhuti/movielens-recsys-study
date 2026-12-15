"""
Recommendation engine for the web demo.

Classical models (our implementation): trained live at startup from the
MovieLens ratings, fully user-keyed.
Deep models (RecBole): served from the cached full-sort score matrices; the
cache does not store user ids, so they are browsed as anonymous test cases.
"""
import json
import pathlib

import numpy as np

BACKEND = pathlib.Path(__file__).resolve().parent
DATA = BACKEND.parent / "data"

import sys
sys.path.insert(0, str(BACKEND))
from recsys_eval import (build_index, temporal_split, to_sparse, fit_and_score,
                         Popularity, ItemKNN, UserKNN, SVDCF, Hybrid, ALS)  # noqa: E402

CLASSICAL = {
    "Popularity": lambda: Popularity(),
    "User-KNN": lambda: UserKNN(k=20),
    "Item-KNN": lambda: ItemKNN(k=200),
    "SVD": lambda: SVDCF(k=32, seed=0),
    "Hybrid": lambda: Hybrid(alpha=0.25, knn_k=200, svd_k=32),
    "ALS": lambda: ALS(k=64, alpha=10.0, reg=0.1, epochs=12, seed=0),
}
DEEP = ("SASRec", "BERT4Rec", "LightGCN")


def load_titles():
    titles, genres = {}, {}
    gnames = [g.split("|")[0] for g in
              (DATA / "u.genre").read_text(encoding="latin-1").splitlines() if g.strip()]
    for line in (DATA / "u.item").open(encoding="latin-1"):
        parts = line.rstrip("\n").split("|")
        if len(parts) < 24:
            continue
        mid = int(parts[0])
        titles[mid] = parts[1]
        flags = [int(x) for x in parts[5:24]]
        genres[mid] = [gnames[j] for j, f in enumerate(flags) if f and j < len(gnames)]
    return titles, genres


class Engine:
    def __init__(self):
        self.titles, self.genres = load_titles()
        self.metrics = json.loads((DATA / "metrics.json").read_text(encoding="utf-8"))

        # ---------- raw ratings ----------
        self.user_ratings = {}
        rows = []
        for line in (DATA / "u.data").open(encoding="latin-1"):
            if not line.strip():
                continue
            u, i, r, t = line.split("\t")[:4]
            u, i, r, t = int(u), int(i), float(r), int(t)
            self.user_ratings.setdefault(u, []).append((i, r, t))
            if r >= 4:
                rows.append((u, i, r, t))
        for u in self.user_ratings:
            self.user_ratings[u].sort(key=lambda x: x[2])

        # ---------- classical pipeline (same frozen protocol) ----------
        data, n_users, n_items = build_index(rows)
        self.cls_users = sorted({r[0] for r in rows})
        self.cls_items = sorted({r[1] for r in rows})
        self.u2idx = {u: k for k, u in enumerate(self.cls_users)}
        self.i2orig = {k: i for k, i in enumerate(self.cls_items)}
        train, val, test = temporal_split(data, n_users)
        self.train_lists = train
        self.test_item = {}
        for k in range(n_users):
            if test[k]:
                self.test_item[self.cls_users[k]] = self.i2orig[test[k][0]]
        R = to_sparse(train, n_users, n_items)
        self.pop_counts = np.bincount(
            np.concatenate([np.asarray(t, dtype=np.int64) for t in train if t]),
            minlength=n_items).astype(np.float64)
        self.n_items = n_items

        # Expensive matrices are computed once and cached on disk so the
        # deployed app starts in seconds instead of retraining every boot.
        cache = DATA / "precomputed.npz"
        if cache.exists():
            z = np.load(cache)
            self.cls_scores = {name: z[f"sc_{name}"] for name in CLASSICAL}
            self.item_sim, self.item_co = z["item_sim"], z["item_co"]
        else:
            self.cls_scores = {}
            for name, factory in CLASSICAL.items():
                sc = fit_and_score(factory(), R, n_users, n_items).astype(np.float32)
                for k in range(n_users):
                    sc[k, train[k]] = -np.inf
                self.cls_scores[name] = sc

            # ---------- movie-to-movie view ----------
            Rf = R.tocsr().astype(np.float64)
            co = (Rf.T @ Rf).toarray().astype(np.float32)      # co-like counts
            norms = np.sqrt(np.asarray(Rf.multiply(Rf).sum(axis=0)).ravel())
            norms[norms == 0] = 1.0
            Rn = Rf.multiply(1.0 / norms)
            sim = (Rn.T @ Rn).toarray().astype(np.float32)      # cosine similarity
            np.fill_diagonal(sim, 0.0)
            np.fill_diagonal(co, 0.0)
            self.item_sim, self.item_co = sim, co
            np.savez_compressed(
                cache, item_sim=sim, item_co=co,
                **{f"sc_{name}": v for name, v in self.cls_scores.items()})

        self.o2i = {orig: k for k, orig in enumerate(self.cls_items)}
        self.movie_rating = {}
        for u, lst in self.user_ratings.items():
            for item, rating, _ts in lst:
                s, n = self.movie_rating.get(item, (0.0, 0))
                self.movie_rating[item] = (s + rating, n + 1)

        # ---------- deep caches ----------
        self.item_t2o = {int(k): v for k, v in
                         json.loads((DATA / "item_map_shared.json").read_text(encoding="utf-8")).items()}
        self.deep = {}
        for name in DEEP:
            z = np.load(DATA / f"ml100k_{name}_k10.npz")
            self.deep[name] = {
                "scores": z["scores"].astype(np.float32),
                "gt": z["gt"],
                "pop": z["pop"],
                "n_items": int(z["n_items"]),
            }

    # ---------------------------------------------------------------- helpers
    def movie(self, orig):
        return {"id": orig, "title": self.titles.get(orig, f"item {orig}"),
                "genres": self.genres.get(orig, [])}

    @staticmethod
    def _topk(row, k):
        k = min(k, len(row))
        top = np.argpartition(-row, k - 1)[:k]
        return top[np.argsort(-row[top])]

    def history(self, user):
        out = []
        for item, rating, ts in sorted(self.user_ratings.get(user, []), key=lambda x: -x[2]):
            m = self.movie(item)
            m["rating"] = rating
            out.append(m)
        return out

    def recommend(self, model, who, k=10, lam=0.0):
        if model in self.cls_scores:
            idx = self.u2idx.get(who)
            if idx is None:
                return None
            row = self.cls_scores[model][idx].astype(np.float64)
            pop = self.pop_counts
            n = self.n_items
        elif model in self.deep:
            d = self.deep[model]
            if who < 0 or who >= d["scores"].shape[0]:
                return None
            row = d["scores"][who].astype(np.float64)
            pop = d["pop"]
            n = d["n_items"]
        else:
            return None

        pop = np.maximum(pop, 1e-12)
        total = pop.sum()
        base_top = self._topk(row, k)
        if lam > 0:
            adj = row * np.power((1.0 / n) / (pop / total), lam)
        else:
            adj = row
        top = self._topk(adj, k)

        if model in self.cls_scores:
            items = [{**self.movie(self.i2orig[int(t)]), "score": float(adj[t])} for t in top]
            base = [{**self.movie(self.i2orig[int(t)]), "score": float(row[t])} for t in base_top]
            actual = self.test_item.get(who)
        else:
            items = [{**self.movie(self.item_t2o.get(int(t), -1)), "score": float(adj[t])} for t in top]
            base = [{**self.movie(self.item_t2o.get(int(t), -1)), "score": float(row[t])} for t in base_top]
            actual = self.item_t2o.get(int(self.deep[model]["gt"][who]))

        hit = any(it["id"] == actual for it in items) if actual is not None else None
        return {
            "model": model, "who": who, "k": k, "lambda": lam,
            "items": items, "base_items": base,
            "actual_next": self.movie(actual) if actual is not None else None,
            "hit": hit,
            "avg_pop": float(np.mean([pop[t] for t in top])),
            "avg_pop_base": float(np.mean([pop[t] for t in base_top])),
        }

    # ---------------------------------------------------------- movie mode
    def movie_info(self, orig):
        n = int(self.pop_counts[self.o2i[orig]]) if orig in self.o2i else 0
        s, cnt = self.movie_rating.get(orig, (0.0, 0))
        return {**self.movie(orig), "n_likes": n, "n_ratings": cnt,
                "avg_rating": round(s / cnt, 2) if cnt else None}

    def movies(self):
        out = []
        for orig, title in self.titles.items():
            out.append({"id": orig, "title": title,
                        "n": int(self.pop_counts[self.o2i[orig]])
                        if orig in self.o2i else 0})
        return sorted(out, key=lambda x: x["title"].lower())

    def recommend_movie(self, orig, k=10, lam=0.0):
        if orig not in self.o2i:
            return None
        idx = self.o2i[orig]
        row = self.item_sim[idx].astype(np.float64)
        pop = np.maximum(self.pop_counts, 1e-12)
        total = pop.sum()
        n = self.n_items
        base_top = self._topk(row, k)
        adj = row * np.power((1.0 / n) / (pop / total), lam) if lam > 0 else row
        top = self._topk(adj, k)
        items = [{**self.movie(self.i2orig[int(t)]), "score": float(adj[t]),
                  "co": int(self.item_co[idx, t])} for t in top]
        base = [{**self.movie(self.i2orig[int(t)]), "score": float(row[t]),
                 "co": int(self.item_co[idx, t])} for t in base_top]
        raw = np.argsort(-self.item_co[idx])[:5]
        evidence = [{**self.movie(self.i2orig[int(t)]),
                     "co": int(self.item_co[idx, t])} for t in raw]
        return {"movie": self.movie_info(orig), "items": items, "base_items": base,
                "co_watched": evidence, "k": k, "lambda": lam,
                "avg_pop": float(np.mean([pop[t] for t in top])),
                "avg_pop_base": float(np.mean([pop[t] for t in base_top]))}

    def meta(self):
        models = []
        for name in list(CLASSICAL) + list(DEEP):
            m = self.metrics.get(name, {})
            models.append({"id": name, "kind": "classical" if name in CLASSICAL else "deep",
                           "hr": m.get("hr"), "ndcg": m.get("ndcg"),
                           "coverage": m.get("coverage"), "avgpop": m.get("avgpop"),
                           "seeds": m.get("seeds")})
        return {"models": models,
                "classical_users": self.cls_users,
                "deep_cases": {name: int(self.deep[name]["scores"].shape[0]) for name in DEEP},
                "n_movies": len(self.titles)}
