const state = {
  meta: null, mode: "user", model: "SASRec", who: 0, movieId: null,
  movies: [], k: 10, lam: 0, last: null,
};

const $ = (id) => document.getElementById(id);
const api = async (path) => {
  const r = await fetch(path);
  if (!r.ok) throw new Error((await r.json()).detail || r.statusText);
  return r.json();
};
const kindOf = (id) => state.meta.models.find((m) => m.id === id).kind;

const MODEL_EXPLAIN = {
  "Popularity": "Everyone gets the same globally popular list - no personalisation, just the head of the catalogue.",
  "User-KNN": "Neighbours are the 20 users whose rating vectors are most similar; their liked movies are voted up.",
  "Item-KNN": "Scores come from movies co-liked by the same users as your movies (item-item cosine similarity).",
  "SVD": "The whole user-movie matrix is compressed into 32 latent taste factors; a score is user taste × movie traits.",
  "Hybrid": "A 0.25/0.75 blend of the Item-KNN and SVD score lists, combining local similarity with global factors.",
  "ALS": "Confidence-weighted matrix factorisation: a like is a strong signal and a missing rating means 'unknown', not 'disliked'.",
  "SASRec": "Self-attention over your recent movie sequence - it learns which earlier movies matter most for the next one.",
  "BERT4Rec": "A bidirectional Transformer: it reads context from both sides of a hidden movie before predicting it.",
  "LightGCN": "Graph propagation over user-movie links; popular movies have many links, so they dominate the lists.",
};

/* ---------------------------------------------------------------- posters */
function hashHue(str) {
  let h = 0;
  for (let i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) % 360;
  return h;
}
function initials(title) {
  const words = title.replace(/[^A-Za-z ]/g, "").split(" ").filter((w) => w.length > 2);
  return (words.slice(0, 2).map((w) => w[0]).join("") || title[0] || "?").toUpperCase();
}
const POSTER_COLORS = ["#1f4e79", "#6b2737", "#2d5a3d", "#5b3a6e",
                       "#7a4a1d", "#244a5e", "#5e2c4a", "#3d4a2c"];
function posterHTML(title) {
  const c = POSTER_COLORS[hashHue(title) % POSTER_COLORS.length];
  return `<div class="poster" style="background:${c}">${initials(title)}</div>`;
}

/* ---------------------------------------------------------------- models */
function renderModels() {
  const classical = $("models-classical"), deep = $("models-deep");
  classical.innerHTML = ""; deep.innerHTML = "";
  const maxN = Math.max(...state.meta.models.map((m) => m.ndcg));
  state.meta.models.forEach((m) => {
    const b = document.createElement("button");
    b.className = "model" + (m.id === state.model ? " active" : "");
    b.innerHTML = `<div class="name">${m.id}</div>
      <div class="metric">NDCG ${m.ndcg.toFixed(3)} · HR ${m.hr.toFixed(3)}</div>
      <div class="mini-bar"><i style="width:${(m.ndcg / maxN) * 100}%"></i></div>`;
    b.onclick = () => selectModel(m.id);
    (m.kind === "classical" ? classical : deep).appendChild(b);
  });
}

function renderLeaderboard() {
  const box = $("leaderboard");
  const rows = [...state.meta.models].sort((a, b) => b.ndcg - a.ndcg);
  const max = rows[0].ndcg;
  box.innerHTML = rows.map((m) =>
    `<div class="lb-row"><span class="lb-name">${m.id}</span>
      <div class="lb-track"><div class="lb-fill" style="width:${(m.ndcg / max) * 100}%"></div></div>
      <span class="lb-val">${m.ndcg.toFixed(3)}</span></div>`).join("");
}

function selectModel(id) {
  state.model = id;
  if (state.mode === "user") {
    state.who = kindOf(id) === "classical" ? state.meta.classical_users[0] : 0;
    $("who").value = state.who;
    $("who-label").textContent = kindOf(id) === "classical" ? "User" : "Test case";
    $("deep-hint").hidden = kindOf(id) !== "deep";
    loadUser();
  }
  renderModels();
  recommend();
}

/* ---------------------------------------------------------------- modes */
function setMode(mode) {
  state.mode = mode;
  $("mode-user").classList.toggle("active", mode === "user");
  $("mode-movie").classList.toggle("active", mode === "movie");
  $("user-controls").hidden = mode !== "user";
  $("movie-controls").hidden = mode !== "movie";
  $("movie-info").hidden = mode !== "movie";
  $("movie-hint").hidden = mode !== "movie";
  $("deep-hint").hidden = mode !== "user" || kindOf(state.model) !== "deep";
  $("history-wrap").hidden = true;
  $("reveal-box").hidden = true;
  $("compare-wrap").hidden = true;
  $("models-panel").classList.toggle("dim", mode === "movie");
  if (mode === "user") loadUser();
  recommend();
}

/* ---------------------------------------------------------------- inputs */
async function loadUser() {
  if (state.mode !== "user" || kindOf(state.model) !== "classical") return;
  try {
    const u = await api(`/api/user/${state.who}`);
    $("history-wrap").hidden = false;
    $("history").innerHTML = u.history
      .map((m) => `<span class="chip">${m.title} · ${m.rating}★</span>`).join("");
  } catch { $("history-wrap").hidden = true; }
}

async function loadMovies() {
  state.movies = await api("/api/movies");
  if (state.movieId == null && state.movies.length) {
    state.movieId = (state.movies.find((m) => m.n > 0) || state.movies[0]).id;
  }
  $("movie").value = labelOf(state.movieId);
}
const labelOf = (id) => {
  const m = state.movies.find((x) => x.id === id);
  return m ? m.title : "";
};

/* ---------------------------------------------------------------- movie dialog */
function renderMovieList(query) {
  const q = (query || "").toLowerCase();
  const list = state.movies
    .filter((m) => !q || m.title.toLowerCase().includes(q))
    .slice(0, 300);
  $("dlg-list").innerHTML = list.length
    ? list.map((m) => `<button class="dlg-item${m.id === state.movieId ? " active" : ""}${m.n === 0 ? " disabled" : ""}" data-id="${m.id}">
         <span>${m.title}</span><span class="cnt">${m.n} likes</span></button>`).join("")
    : `<div class="empty">No movie matches “${query}”.</div>`;
  $("dlg-list").querySelectorAll(".dlg-item:not(.disabled)").forEach((b) => {
    b.onclick = () => { setMovie(Number(b.dataset.id)); $("movie-dialog").close(); };
  });
}

function openMovieDialog() {
  $("dlg-search").value = "";
  renderMovieList("");
  $("movie-dialog").showModal();
  $("dlg-search").focus();
}

function setMovie(id) {
  state.movieId = id;
  $("movie").value = labelOf(id);
  recommend();
}

function stepMovie(delta) {
  const usable = state.movies.filter((m) => m.n > 0);
  if (!usable.length) return;
  let i = usable.findIndex((m) => m.id === state.movieId);
  i = (i + delta + usable.length) % usable.length;
  setMovie(usable[i].id);
}

/* ---------------------------------------------------------------- recommend */
function explain(res) {
  const bits = [];
  if (state.mode === "user") {
    bits.push(`<b>${state.model}</b>: ${MODEL_EXPLAIN[state.model]}`);
    if (kindOf(state.model) === "deep") {
      bits.push("This is an anonymous test case, because the cached deep scores store no user ids.");
    }
  } else {
    const m = res.movie;
    bits.push(`<b>Because you picked ${m.title}</b> (${m.genres.join(", ") || "no genre"}): candidates are the movies most often co-liked by the same users, ranked by cosine similarity.`);
  }
  if (state.lam > 0) {
    bits.push(`<b>CDR λ = ${state.lam.toFixed(2)}</b> divides each score by popularity<sup>λ</sup>, so famous films lose ground: average popularity ${res.avg_pop_base.toFixed(0)} → <b>${res.avg_pop.toFixed(0)}</b>. The list below shows what moved.`);
  } else {
    bits.push("λ = 0, so this is the unmodified model ranking. Slide λ up to watch the list change.");
  }
  return `<div class="explain">${bits.join("<br/>")}</div>`;
}

async function recommend() {
  const list = $("rec-list");
  list.innerHTML = `<div class="sk"></div><div class="sk"></div><div class="sk"></div>`;
  $("diff-wrap").hidden = true;
  try {
    let res;
    if (state.mode === "user") {
      res = await api(`/api/recommend?model=${encodeURIComponent(state.model)}` +
                      `&who=${state.who}&k=${state.k}&lam=${state.lam}`);
    } else {
      if (state.movieId == null) throw new Error("pick a movie first");
      res = await api(`/api/recommend_movie?movie=${state.movieId}&k=${state.k}&lam=${state.lam}`);
      renderMovieInfo(res.movie);
    }
    state.last = res;
    const max = Math.max(...res.items.map((x) => x.score), 1e-9);
    list.innerHTML = res.items.map((it, i) => `
      <li style="animation-delay:${i * 30}ms">
        <div class="rank">${i + 1}</div>
        ${posterHTML(it.title)}
        <div>
          <div class="title">${it.title}</div>
          <div class="genres">${it.genres.join(" · ") || "no genre"}${it.co != null ? ` · ${it.co} also liked` : ""}</div>
        </div>
        <div class="bar-wrap">
          <div class="bar" data-w="${Math.max(4, Math.round((it.score / max) * 100))}"></div>
          <div class="score">${it.score.toFixed(3)}</div>
        </div>
      </li>`).join("");
    requestAnimationFrame(() => document.querySelectorAll(".bar").forEach((b) => {
      b.style.width = b.dataset.w + "%";
    }));

    const badge = $("pop-badge");
    badge.hidden = false;
    badge.className = state.lam > 0 ? "badge" : "badge warn";
    badge.textContent = state.lam > 0
      ? `Avg popularity ${res.avg_pop_base.toFixed(0)} → ${res.avg_pop.toFixed(0)}`
      : `Avg popularity ${res.avg_pop.toFixed(0)}`;

    const old = document.querySelector(".explain");
    if (old) old.remove();
    list.insertAdjacentHTML("beforebegin", explain(res));
    renderDiff(res);
  } catch (e) {
    list.innerHTML = `<div class="empty">${e.message}</div>`;
  }
}

function renderMovieInfo(m) {
  $("movie-info").hidden = false;
  $("movie-info").innerHTML =
    `<span class="chip">${m.genres.join(" · ") || "no genre"}</span>` +
    `<span class="chip">${m.n_likes} likes</span>` +
    `<span class="chip">${m.n_ratings} ratings</span>` +
    (m.avg_rating ? `<span class="chip">avg ${m.avg_rating}★</span>` : "");
}

/* ---------------------------------------------------------------- diff view */
function renderDiff(res) {
  if (state.lam <= 0) { $("diff-wrap").hidden = true; return; }
  $("diff-wrap").hidden = false;
  $("diff-lam").textContent = state.lam.toFixed(2);
  const before = new Map(res.base_items.map((it, i) => [it.id, i + 1]));
  const afterIds = new Set(res.items.map((it) => it.id));
  const rows = [];
  res.items.forEach((it, i) => {
    const pos = i + 1;
    const was = before.get(it.id);
    let tag;
    if (was == null) tag = `<span class="mv-new">NEW</span>`;
    else if (was > pos) tag = `<span class="mv-up">▲ ${was - pos}</span>`;
    else if (was < pos) tag = `<span class="mv-down">▼ ${pos - was}</span>`;
    else tag = `<span class="mv-same">=</span>`;
    rows.push(`<div class="diff-row"><span>${posterHTML(it.title).slice(0, 0)}${it.title}</span><span>#${pos}</span>${tag}</div>`);
  });
  res.base_items.forEach((it, i) => {
    if (!afterIds.has(it.id)) {
      rows.push(`<div class="diff-row"><span>${it.title}</span><span>was #${i + 1}</span><span class="mv-out">OUT</span></div>`);
    }
  });
  $("diff-list").innerHTML = rows.join("");
}

/* ---------------------------------------------------------------- compare */
async function compareAll() {
  if (state.mode !== "user") { toast("Compare works in 'By user' mode"); return; }
  const classical = state.meta.models.filter((m) => m.kind === "classical").map((m) => m.id);
  const who = kindOf(state.model) === "classical"
    ? state.who : state.meta.classical_users[0];
  $("compare-wrap").hidden = false;
  $("compare-grid").innerHTML = `<div class="empty">Loading all ${classical.length} models…</div>`;
  const cols = await Promise.all(classical.map(async (id) => {
    try {
      const r = await api(`/api/recommend?model=${encodeURIComponent(id)}&who=${who}&k=5&lam=0`);
      return `<div class="cmp-col"><div class="cmp-head">${id}</div>
        <ol>${r.items.map((it) => `<li>${it.title}</li>`).join("")}</ol></div>`;
    } catch {
      return `<div class="cmp-col"><div class="cmp-head">${id}</div><div class="empty">n/a</div></div>`;
    }
  }));
  $("compare-grid").innerHTML = cols.join("");
  toast(`Compared all classical models for user ${who}`);
}

/* ---------------------------------------------------------------- reveal */
function reveal() {
  if (!state.last) return;
  const box = $("reveal-box");
  box.hidden = false;
  if (state.mode === "user") {
    const a = state.last.actual_next;
    if (!a) { box.textContent = "No held-out movie available."; return; }
    box.innerHTML = `The movie this user actually watched next: <b>${a.title}</b> ` +
      (state.last.hit ? `<span class="hit">· found in top-${state.k} ✓</span>`
                      : `<span class="miss">· not in top-${state.k} ✗</span>`);
  } else {
    const ev = state.last.co_watched || [];
    box.innerHTML = ev.length
      ? "Most co-watched with this movie: " + ev.map((m) => `<b>${m.title}</b> (${m.co})`).join(", ")
      : "No co-watch evidence.";
  }
}

/* ---------------------------------------------------------------- toast */
let toastTimer;
function toast(msg) {
  const t = $("toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 2200);
}

/* ---------------------------------------------------------------- boot */
async function boot() {
  state.meta = await api("/api/meta");
  $("stat-pill").textContent = `${state.meta.models.length} models · ${state.meta.n_movies} movies`;
  renderModels();
  renderLeaderboard();
  await loadMovies();
  selectModel("SASRec");
}

$("mode-user").onclick = () => setMode("user");
$("mode-movie").onclick = () => setMode("movie");
$("prev").onclick = () => { state.who = Math.max(0, state.who - 1); $("who").value = state.who; loadUser(); recommend(); };
$("next").onclick = () => { state.who += 1; $("who").value = state.who; loadUser(); recommend(); };
$("random").onclick = () => {
  if (kindOf(state.model) === "classical") {
    const us = state.meta.classical_users;
    state.who = us[Math.floor(Math.random() * us.length)];
  } else {
    state.who = Math.floor(Math.random() * state.meta.deep_cases[state.model]);
  }
  $("who").value = state.who; loadUser(); recommend();
};
$("who").onchange = (e) => { state.who = Number(e.target.value); loadUser(); recommend(); };
$("movie").onclick = openMovieDialog;
$("dlg-close").onclick = () => $("movie-dialog").close();
$("dlg-search").oninput = (e) => renderMovieList(e.target.value);
$("m-prev").onclick = () => stepMovie(-1);
$("m-next").onclick = () => stepMovie(1);
$("m-random").onclick = () => stepMovie(Math.floor(Math.random() * 50) + 1);
$("k").onchange = (e) => { state.k = Number(e.target.value); recommend(); };
$("lam").oninput = (e) => { state.lam = Number(e.target.value); $("lam-out").textContent = state.lam.toFixed(2); };
$("lam").onchange = recommend;
$("run").onclick = recommend;
$("reveal").onclick = reveal;
$("compare").onclick = compareAll;
document.addEventListener("keydown", (e) => {
  if (e.target.tagName === "INPUT") return;
  if (e.key === "ArrowRight") $("next").click();
  if (e.key === "ArrowLeft") $("prev").click();
  if (e.key.toLowerCase() === "r") recommend();
});

boot();
