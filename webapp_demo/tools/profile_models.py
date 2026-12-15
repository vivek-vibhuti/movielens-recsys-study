import sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "backend"))
import numpy as np
from recsys_eval import (build_index, temporal_split, to_sparse, fit_and_score,
                         Popularity, ItemKNN, UserKNN, SVDCF, Hybrid, ALS)

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
rows = []
for line in (DATA / "u.data").open(encoding="latin-1"):
    if not line.strip():
        continue
    u, i, r, t = line.split("\t")[:4]
    if float(r) >= 4:
        rows.append((int(u), int(i), float(r), int(t)))
data, nu, ni = build_index(rows)
train, val, test = temporal_split(data, nu)
R = to_sparse(train, nu, ni)
print("matrix", R.shape, R.nnz, flush=True)
for name, factory in [("Popularity", Popularity), ("ItemKNN", lambda: ItemKNN(k=200)),
                      ("UserKNN", lambda: UserKNN(k=20)), ("SVD", lambda: SVDCF(k=32, seed=0)),
                      ("Hybrid", lambda: Hybrid(alpha=0.25, knn_k=200, svd_k=32)),
                      ("ALS", lambda: ALS(k=64, alpha=10.0, reg=0.1, epochs=12, seed=0))]:
    t = time.time()
    fit_and_score(factory(), R, nu, ni)
    print(f"{name}: {time.time()-t:.1f}s", flush=True)
