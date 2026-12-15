import sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "backend"))
import recsys_eval as re

rows = []
for line in open(str(pathlib.Path(__file__).resolve().parents[1] / "data" / "u.data"), encoding="latin-1"):
    u, i, r, ts = line.split("\t")[:4]
    if float(r) >= 4:
        rows.append((int(u), int(i), float(r), int(ts)))
data, nu, ni = re.build_index(rows)
tr, va, te = re.temporal_split(data, nu)
R = re.to_sparse(tr, nu, ni)

h = re.Hybrid(alpha=0.25, knn_k=200, svd_k=32)
t = time.time(); h.fit(R); print("hybrid.fit", round(time.time() - t, 1), flush=True)
t = time.time(); a = h.knn.rank_scores(R, nu, ni); print("knn.rank", round(time.time() - t, 1), flush=True)
t = time.time(); b = h.svd.rank_scores(R, nu, ni); print("svd.rank", round(time.time() - t, 1), flush=True)
t = time.time(); c = h.rank_scores(R, nu, ni); print("hybrid.rank", round(time.time() - t, 1), flush=True)
print("done", c.shape)
