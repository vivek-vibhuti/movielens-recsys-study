"""Build the static HF Space app: same UI, but the API is computed in the browser."""
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "webapp_demo" / "frontend"
DST = ROOT / "webapp_demo" / "hf_static"
(DST / "data").mkdir(parents=True, exist_ok=True)

for name in ("index.html", "style.css", "story.html", "story.css", "story.js"):
    shutil.copy2(SRC / name, DST / name)

OLD_API = """const api = async (path) => {
  const r = await fetch(path);
  if (!r.ok) throw new Error((await r.json()).detail || r.statusText);
  return r.json();
};"""

NEW_API = r"""/* ---- static data layer: same interface as the FastAPI backend ---- */
const D = { meta: null, movieMap: new Map(), pop: null, total: 0, n: 0,
            recs: new Map(), classical: new Set() };

async function loadJSON(p) {
  const r = await fetch(p);
  if (!r.ok) throw new Error("could not load " + p);
  return r.json();
}
async function ensure(key, file, after) {
  if (D[key] == null) { D[key] = await loadJSON(file); if (after) after(D[key]); }
  return D[key];
}
const loadMovieData = () => ensure("movies", "data/movies.json",
  (list) => list.forEach((m) => D.movieMap.set(m.id, m)));
const loadPop = () => ensure("pop", "data/pop.json", (pp) => {
  D.pop = pp;
  D.total = Object.values(pp).reduce((a, b) => a + b, 0);
});
const item = (id) => ({ id, ...(D.movieMap.get(id) || { title: "item " + id, genres: [] }) });
const mean = (a) => a.reduce((x, y) => x + y, 0) / Math.max(a.length, 1);

const api = async (path) => {
  const u = new URL(path, location.origin);
  const p = u.pathname, q = u.searchParams;

  if (p === "/api/meta") {
    return ensure("meta", "data/meta.json", (m) => {
      D.n = m.n_items;
      m.models.forEach((x) => { if (x.kind === "classical") D.classical.add(x.id); });
    });
  }
  if (p === "/api/movies") { await loadMovieData(); return D.movies; }

  if (p.startsWith("/api/user/")) {
    const uid = Number(p.split("/").pop());
    await loadMovieData();
    const h = await ensure("history", "data/history.json");
    const a = await ensure("actualUser", "data/actual_user.json");
    if (!h[uid]) throw new Error("user " + uid + " is not in the evaluation set");
    return { user: uid,
             history: h[uid].map((x) => ({ ...item(x.id), rating: x.rating })),
             actual_next: a[uid] != null ? item(a[uid]) : null };
  }

  if (p === "/api/recommend") {
    const model = q.get("model"), who = Number(q.get("who"));
    const k = Number(q.get("k")), lam = Number(q.get("lam"));
    await loadMovieData(); await loadPop();
    if (!D.recs.has(model)) D.recs.set(model, await loadJSON(`data/recs_${model}.json`));
    const cand = D.recs.get(model)[who];
    if (!cand) throw new Error("index out of range");

    const base = cand.slice(0, k).map(([id, sc]) => ({ ...item(id), score: sc }));
    const adj = cand.map(([id, sc]) => [id, lam > 0
      ? sc * Math.pow((1 / D.n) / ((D.pop[id] || 1e-12) / D.total), lam) : sc]);
    adj.sort((a, b) => b[1] - a[1]);
    const top = adj.slice(0, k);
    const items = top.map(([id, sc]) => ({ ...item(id), score: sc }));

    let actual = null;
    if (D.classical.has(model)) {
      const au = await ensure("actualUser", "data/actual_user.json");
      actual = au[who] ?? null;
    } else {
      const ad = await ensure("actualDeep", "data/actual_deep.json");
      actual = ad[model]?.[who] ?? null;
    }
    return { model, who, k, lambda: lam, items, base_items: base,
             avg_pop: mean(top.map(([id]) => D.pop[id] || 0)),
             avg_pop_base: mean(base.map((b) => D.pop[b.id] || 0)),
             actual_next: actual != null ? item(actual) : null,
             hit: actual != null ? items.some((x) => x.id === actual) : null };
  }

  if (p === "/api/recommend_movie") {
    const mid = Number(q.get("movie")), k = Number(q.get("k")), lam = Number(q.get("lam"));
    await loadMovieData(); await loadPop();
    const sim = await ensure("sim", "data/sim.json");
    const entry = sim[mid];
    if (!entry) throw new Error("movie has no interactions in the evaluation set");
    const base = entry.slice(0, k).map(([id, sc, co]) => ({ ...item(id), score: sc, co }));
    const adj = entry.map(([id, sc, co]) => [id, lam > 0
      ? sc * Math.pow((1 / D.n) / ((D.pop[id] || 1e-12) / D.total), lam) : sc, co]);
    adj.sort((a, b) => b[1] - a[1]);
    const top = adj.slice(0, k);
    const mi = D.movieMap.get(mid) || item(mid);
    return { movie: { ...mi, n_likes: D.pop[mid] || 0 },
             items: top.map(([id, sc, co]) => ({ ...item(id), score: sc, co })),
             base_items: base,
             co_watched: [...entry].sort((a, b) => b[2] - a[2]).slice(0, 5)
               .map(([id, , co]) => ({ ...item(id), co })),
             k, lambda: lam,
             avg_pop: mean(top.map(([id]) => D.pop[id] || 0)),
             avg_pop_base: mean(base.map((b) => D.pop[b.id] || 0)) };
  }
  throw new Error("unknown endpoint " + p);
};"""

src = (SRC / "app.js").read_text(encoding="utf-8")
assert OLD_API in src, "api function not found"
out = src.replace(OLD_API, NEW_API)
# the static app loads movies inside the api layer already
(DST / "app.js").write_text(out, encoding="utf-8")
print("wrote", DST / "app.js", len(out), "chars")
