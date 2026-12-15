"""Export the data needed by the fully static app (no Python backend)."""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "webapp_demo" / "backend"))
from core import Engine  # noqa: E402

OUT = ROOT / "webapp_demo" / "hf_static" / "data"
OUT.mkdir(parents=True, exist_ok=True)
TOPK = 100
SIMK = 50

e = Engine()
dump = lambda name, obj: (OUT / name).write_text(
    json.dumps(obj, separators=(",", ":")), encoding="utf-8")


def r4(x):
    return round(float(x), 4)


# ---------------- meta ----------------
meta = e.meta()
meta["n_items"] = e.n_items
dump("meta.json", meta)

# ---------------- movies ----------------
movies = []
for m in e.movies():
    info = e.movie_info(m["id"])
    movies.append({"id": m["id"], "title": m["title"], "genres": info["genres"],
                   "n_likes": info["n_likes"], "n_ratings": info["n_ratings"],
                   "avg_rating": info["avg_rating"]})
dump("movies.json", movies)

# ---------------- popularity ----------------
pop = {int(e.i2orig[i]): float(e.pop_counts[i]) for i in range(e.n_items)}
dump("pop.json", pop)

# ---------------- history + actual next ----------------
history = {}
for u in e.cls_users:
    history[u] = [{"id": item, "rating": rating}
                  for item, rating, _ in sorted(e.user_ratings.get(u, []),
                                               key=lambda x: -x[2])
                  if rating >= 4][:40]
dump("history.json", history)
dump("actual_user.json", {int(u): int(it) for u, it in e.test_item.items()})
actual_deep = {name: [int(e.item_t2o.get(int(t), -1)) for t in e.deep[name]["gt"]]
               for name in e.deep}
dump("actual_deep.json", actual_deep)

# ---------------- per-model candidate lists ----------------
for name, mat in e.cls_scores.items():
    recs = {}
    for idx in range(mat.shape[0]):
        row = mat[idx].astype(np.float64)
        top = np.argsort(-row)[:TOPK]
        top = [t for t in top if np.isfinite(row[t])]
        recs[int(e.cls_users[idx])] = [[int(e.i2orig[t]), r4(row[t])] for t in top]
    dump(f"recs_{name}.json", recs)
    print("recs", name, len(recs))

for name, d in e.deep.items():
    recs = {}
    for case in range(d["scores"].shape[0]):
        row = d["scores"][case].astype(np.float64)
        top = np.argsort(-row)[:TOPK]
        top = [t for t in top if np.isfinite(row[t])]
        recs[case] = [[int(e.item_t2o.get(int(t), -1)), r4(row[t])] for t in top]
    dump(f"recs_{name}.json", recs)
    print("recs", name, len(recs))

# ---------------- movie similarity ----------------
sim = {}
for idx in range(e.n_items):
    order = np.argsort(-e.item_sim[idx])[:SIMK]
    sim[int(e.i2orig[idx])] = [[int(e.i2orig[t]), r4(e.item_sim[idx, t]),
                               int(e.item_co[idx, t])] for t in order]
dump("sim.json", sim)

total = sum(p.stat().st_size for p in OUT.glob("*.json"))
print(f"exported {len(list(OUT.glob('*.json')))} files, {total/1024/1024:.1f} MB total")
