"""
Merge every result source into unified tables + an SVG figure.

Inputs (all optional; missing ones are skipped):
    recsys_results_r4.txt        hand-written baselines (Popularity/UserKNN/
                                 ItemKNN/SVD/Hybrid/ALS), ratings >= 4
    recbole_results.json         deep baselines with RecBole default hparams
    tuning_<ds>_<model>.json     tuned deep baselines (validation-selected)
    debias_<ds>_<model>.json     CDR ablation

Outputs:
    recsys_all_results.md        markdown tables (accuracy / beyond-accuracy split)
    recsys_combined.svg          grouped bar chart
"""
import json
import pathlib

import numpy as np

BASE = pathlib.Path(__file__).resolve().parent
DS_LABEL = {"ml100k": "ML-100K", "ml-1m": "ML-1M", "ml1m": "ML-1M"}

ACC = ["HR@10", "NDCG@10", "MRR@10"]
BEY = ["ItemCoverage@10", "AveragePopularity@10", "TailPercentage@10"]


# --------------------------------------------------------------------------- #
def load_baselines():
    out = {}
    for name in ("recsys_results_r4.txt", "recsys_results.txt"):
        p = BASE / name
        if p.exists():
            break
    else:
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        ds, model = parts[0].strip(), parts[1].strip()
        m = {}
        for tok in parts[2:]:
            if "=" not in tok:
                continue
            k, v = tok.split("=", 1)
            try:
                m[k.strip()] = float(v)
            except ValueError:
                pass
        out.setdefault(ds, {})[model] = {
            "HR@10": m.get("test_HR@10"),
            "NDCG@10": m.get("test_NDCG@10"),
            "MRR@10": m.get("test_MRR@10"),
            "ItemCoverage@10": m.get("test_Coverage"),
            "AveragePopularity@10": m.get("test_AvgPop@10"),
            "TailPercentage@10": m.get("test_Tail%@10"),
        }
    return out


def load_deep():
    out = {}
    p = BASE / "recbole_results.json"
    if not p.exists():
        return out
    raw = json.loads(p.read_text(encoding="utf-8"))
    for ds, models in raw.items():
        for model, r in models.items():
            if "error" in r:
                continue
            out.setdefault(DS_LABEL.get(ds, ds), {})[f"{model} (default)"] = {
                "HR@10": r.get("recall@10"),
                "NDCG@10": r.get("ndcg@10"),
                "MRR@10": r.get("mrr@10"),
                "ItemCoverage@10": r.get("itemcoverage@10"),
                "AveragePopularity@10": r.get("averagepopularity@10"),
                "TailPercentage@10": r.get("tailpercentage@10"),
            }
    return out


def load_checkpoint_evals():
    """Checkpoint-only evaluations (e.g. a run stopped early to free CPU)."""
    out = {}
    for p in BASE.glob("checkpoint_eval_*.json"):
        raw = json.loads(p.read_text(encoding="utf-8"))
        t = raw.get("test_result") or {}
        if not t:
            continue
        ds = DS_LABEL.get(raw["dataset"], raw["dataset"])
        out.setdefault(ds, {})[f"{raw['model']} (best ckpt)"] = {
            "HR@10": t.get("recall@10"),
            "NDCG@10": t.get("ndcg@10"),
            "MRR@10": t.get("mrr@10"),
            "ItemCoverage@10": t.get("itemcoverage@10"),
            "AveragePopularity@10": t.get("averagepopularity@10"),
            "TailPercentage@10": t.get("tailpercentage@10"),
        }
    return out


def load_tuned():
    out = {}
    # Prefer full-grid results; ignore smoke tests and config-transfer stubs.
    paths = [p for p in BASE.glob("tuning_*.json")
             if "smoke" not in p.name and "full" not in p.name]
    full_paths = list(BASE.glob("tuning_ml100k_*_full.json"))
    for p in paths + full_paths:
        raw = json.loads(p.read_text(encoding="utf-8"))
        t = raw.get("test_result") or {}
        if not t:
            continue
        ds = DS_LABEL.get(raw["dataset"], raw["dataset"])
        out.setdefault(ds, {})[f"{raw['model']} (tuned)"] = {
            "HR@10": t.get("recall@10"),
            "NDCG@10": t.get("ndcg@10"),
            "MRR@10": t.get("mrr@10"),
            "ItemCoverage@10": t.get("itemcoverage@10"),
            "AveragePopularity@10": t.get("averagepopularity@10"),
            "TailPercentage@10": t.get("tailpercentage@10"),
        }
    return out


def load_debias():
    out = {}
    for p in BASE.glob("debias_*.json"):
        raw = json.loads(p.read_text(encoding="utf-8"))
        ds = DS_LABEL.get(raw["dataset"], raw["dataset"])
        out[(ds, raw["model"])] = raw
    return out


# --------------------------------------------------------------------------- #
def fmt(v, nd=4):
    return "—" if v is None else f"{v:.{nd}f}"


def table_accuracy(data, order=None):
    lines = ["| Dataset | Model | HR@10 | NDCG@10 | MRR@10 |",
             "|---|---|---:|---:|---:|"]
    for ds in sorted(data):
        models = data[ds]
        names = order or sorted(models, key=lambda m: -(models[m].get("NDCG@10") or 0))
        for name in names:
            if name not in models:
                continue
            m = models[name]
            lines.append(f"| {ds} | {name} | {fmt(m.get('HR@10'))} | "
                         f"{fmt(m.get('NDCG@10'))} | {fmt(m.get('MRR@10'))} |")
    return "\n".join(lines)


def table_beyond(data, order=None):
    lines = ["| Dataset | Model | Coverage@10 | AvgPop@10 | Tail%@10 |",
             "|---|---|---:|---:|---:|"]
    for ds in sorted(data):
        models = data[ds]
        names = order or sorted(models, key=lambda m: -(models[m].get("NDCG@10") or 0))
        for name in names:
            if name not in models:
                continue
            m = models[name]
            lines.append(f"| {ds} | {name} | {fmt(m.get('ItemCoverage@10'))} | "
                         f"{fmt(m.get('AveragePopularity@10'), 2)} | "
                         f"{fmt(m.get('TailPercentage@10'))} |")
    return "\n".join(lines)


def table_tuning_summary():
    rows = []
    paths = [p for p in BASE.glob("tuning_*.json")
             if "smoke" not in p.name and "full" not in p.name
             and not p.name.startswith("tuning_ml100k_")]
    full_paths = list(BASE.glob("tuning_ml100k_*_full.json"))
    for p in sorted(paths + full_paths):
        raw = json.loads(p.read_text(encoding="utf-8"))
        if "trials" not in raw or "test_result" not in raw:
            continue   # transferred-config stub (no local search performed)
        ds = DS_LABEL.get(raw["dataset"], raw["dataset"])
        best = None
        for t in raw["trials"]:
            nd = t["valid_result"].get("ndcg@10")
            if nd is None:
                continue
            if best is None or nd > best[1]:
                best = (t["config"], nd)
        sel = raw["selected_config"]
        rows.append((ds, raw["model"], sel, best[1] if best else None,
                     raw["test_result"].get("ndcg@10"),
                     raw["final_epochs_run"], raw["final_train_seconds"]))
    if not rows:
        return ""
    lines = ["| Dataset | Model | Selected config | Best valid NDCG@10 | Test NDCG@10 | Epochs | Train (s) |",
             "|---|---|---|---:|---:|---:|---:|"]
    for ds, model, sel, vnd, tnd, ep, ts in rows:
        cfg = ", ".join(f"{k}={v:g}" if isinstance(v, (int, float)) else f"{k}={v}"
                        for k, v in sel.items())
        lines.append(f"| {ds} | {model} | `{cfg}` | {fmt(vnd)} | {fmt(tnd)} | {ep} | {ts:.0f} |")
    return "\n".join(lines)


def load_template_table():
    """Section IV table required by the project template.

    Precision@10 comes from the implicit ranking protocol (recsys_results_r4);
    MAE/RMSE come from the explicit rating-prediction track (the same five
    algorithm families). The two are reported side by side with a clear note.
    """
    rp = BASE / "rating_classical_results.json"
    bp = BASE / "recsys_results_r4.txt"
    if not rp.exists() or not bp.exists():
        return ""
    rat = json.loads(rp.read_text(encoding="utf-8"))["models"]
    prec = {}
    for line in bp.read_text(encoding="utf-8").splitlines():
        if not line.startswith("ML-100K"):
            continue
        parts = line.split("\t")
        name = parts[1].split("(")[0].strip()
        for tok in parts[2:]:
            if tok.startswith("test_Precision@10="):
                prec[name] = float(tok.split("=", 1)[1])
    key = {"Popularity": "Popularity", "UserKNN": "UserKNN",
           "ItemKNN": "ItemKNN", "SVD": "SVD", "Hybrid": "Hybrid"}
    lines = ["| Algorithm | MAE | RMSE | Precision@10 |",
             "|---|---:|---:|---:|"]
    for name in ("Popularity", "UserKNN", "ItemKNN", "SVD", "Hybrid"):
        t = rat[key[name]]["test"]
        lines.append(f"| {name} | {t['MAE']:.4f} | {t['RMSE']:.4f} | "
                     f"{fmt(prec.get(name))} |")
    return "\n".join(lines)


def load_multiseed():
    """Mean +/- std across seeds for the deep models.

    Prefers the full-grid re-seed files (seed_ml100k_<model>_full_s*.json) so
    the multi-seed numbers match the full-grid-selected configurations.
    """
    raw = {}
    for model in ("LightGCN", "SASRec", "BERT4Rec"):
        vals = {}
        for s in (2026, 2027, 2028):
            full = BASE / f"seed_ml100k_{model}_full_s{s}.json"
            legacy = BASE / f"seed_ml100k_{model}_s{s}.json"
            p = full if full.exists() else legacy
            if p.exists():
                t = json.loads(p.read_text(encoding="utf-8"))["test_result"]
                for k in ("recall@10", "ndcg@10", "mrr@10", "hit@10",
                          "itemcoverage@10", "averagepopularity@10", "tailpercentage@10"):
                    if k in t:
                        vals.setdefault(k, []).append(float(t[k]))
        if vals:
            raw[model] = {"aggregate": {
                k: {"mean": float(np.mean(v)), "std": float(np.std(v))}
                for k, v in vals.items()}}
            raw[model]["dataset"] = "ML-100K"
            raw[model]["seeds"] = [2026, 2027, 2028]
    lines = ["| Model | HR@10 | NDCG@10 | MRR@10 | Coverage@10 | AvgPop@10 | Tail%@10 |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for model, r in sorted(raw.items()):
        a = r["aggregate"]
        def cell(k, nd=4):
            v = a.get(k)
            return "—" if not v else f"{v['mean']:.{nd}f} ± {v['std']:.{nd}f}"
        lines.append(f"| {model} | {cell('recall@10')} | {cell('ndcg@10')} | "
                     f"{cell('mrr@10')} | {cell('itemcoverage@10')} | "
                     f"{cell('averagepopularity@10', 2)} | {cell('tailpercentage@10')} |")
    return "\n".join(lines)


def load_significance():
    p = BASE / "significance_results.md"
    if not p.exists():
        return ""
    return p.read_text(encoding="utf-8").strip()


def load_baseline_multiseed():
    p = BASE / "baseline_multiseed.md"
    return p.read_text(encoding="utf-8").strip() if p.exists() else ""


def load_ml1m_reduced():
    """ML-1M deep results, aggregated across seeds where available.

    LightGCN: 25 epochs, SASRec: 5 epochs (reduced budget). Budgets are stated
    in the row label so the comparison is never hidden.
    """
    budgets = {"LightGCN": "25 epochs", "SASRec": "5 epochs (reduced)"}
    lines = ["| Model | HR@10 | NDCG@10 | MRR@10 | Coverage@10 | AvgPop@10 |",
             "|---|---:|---:|---:|---:|---:|"]
    added = 0
    for model in ("SASRec", "LightGCN"):
        per_seed = []
        for s in (2026, 2027, 2028):
            p = BASE / f"seed_ml1m_{model}_s{s}.json"
            if p.exists():
                per_seed.append(json.loads(p.read_text(encoding="utf-8"))["test_result"])
        if not per_seed:
            continue
        def cell(k, nd=4):
            vals = [t.get(k) for t in per_seed if t.get(k) is not None]
            if not vals:
                return "—"
            if len(vals) > 1:
                return f"{np.mean(vals):.{nd}f} ± {np.std(vals):.{nd}f}"
            return f"{vals[0]:.{nd}f}"
        label = f"{model} ({len(per_seed)} seed{'s' if len(per_seed) > 1 else ''}, {budgets[model]})"
        lines.append(f"| {label} | {cell('recall@10')} | {cell('ndcg@10')} | "
                     f"{cell('mrr@10')} | {cell('itemcoverage@10')} | "
                     f"{cell('averagepopularity@10', 2)} |")
        added += 1
    return "\n".join(lines) if added else ""


def load_ratings():
    """Secondary explicit-feedback track (MAE / RMSE)."""
    p = BASE / "rating_results.json"
    if not p.exists():
        return ""
    raw = json.loads(p.read_text(encoding="utf-8"))
    lines = ["| Dataset | Model | MAE | RMSE | Selected configuration |",
             "|---|---|---:|---:|---|"]
    for name, res in raw.items():
        for model, r in res["models"].items():
            sel = ", ".join(f"{k}={v}" for k, v in r["selected"].items()) or "—"
            t = r["test"]
            lines.append(f"| {res['dataset']} | {model} | {fmt(t['MAE'])} | "
                         f"{fmt(t['RMSE'])} | {sel} |")
    return "\n".join(lines)


def table_debias(debias):
    lines = ["| Dataset | Base model | Operator | λ | HR@10 | NDCG@10 | Coverage@10 | AvgPop@10 | Tail%@10 | ΔNDCG | p(NDCG) |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for (ds, model), raw in sorted(debias.items()):
        for op, blk in raw["operators"].items():
            s = blk["selected"]
            lines.append(
                f"| {ds} | {model} | {op} | {blk['selected_lambda']:g} | "
                f"{fmt(s.get('HR@10'))} | {fmt(s.get('NDCG@10'))} | "
                f"{fmt(s.get('ItemCoverage@10'))} | {fmt(s.get('AveragePopularity@10'), 2)} | "
                f"{fmt(s.get('TailPercentage@10'))} | {blk['delta_ndcg']:+.4f} | "
                f"{blk['p_ndcg']:.3f} |")
    return "\n".join(lines)


def table_sweep(debias, op="cdr"):
    blocks = []
    for (ds, model), raw in sorted(debias.items()):
        if op not in raw["operators"]:
            continue
        b = raw["base"]
        lines = [f"**{ds} / {model} — {op} sweep on VALIDATION** "
                 f"(λ=0 is the unmodified model)", "",
                 "| λ | HR@10 | NDCG@10 | Coverage@10 | AvgPop@10 | Tail%@10 |",
                 "|---:|---:|---:|---:|---:|---:|",
                 f"| 0 (base) | {fmt(b.get('HR@10'))} | {fmt(b.get('NDCG@10'))} | "
                 f"{fmt(b.get('ItemCoverage@10'))} | {fmt(b.get('AveragePopularity@10'), 2)} | "
                 f"{fmt(b.get('TailPercentage@10'))} |"]
        for r in raw["operators"][op]["sweep"]:
            if r["lambda"] == 0:
                continue
            mark = " **←**" if r["lambda"] == raw["operators"][op]["selected_lambda"] else ""
            lines.append(f"| {r['lambda']:g}{mark} | {fmt(r.get('HR@10'))} | "
                         f"{fmt(r.get('NDCG@10'))} | {fmt(r.get('ItemCoverage@10'))} | "
                         f"{fmt(r.get('AveragePopularity@10'), 2)} | "
                         f"{fmt(r.get('TailPercentage@10'))} |")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


# --------------------------------------------------------------------------- #
def svg_chart(data, path):
    datasets = sorted(data)
    families = []
    for ds in datasets:
        for m in data[ds]:
            base = m.split("(")[0].strip()
            if base not in families:
                families.append(base)
    colors = ["#0b5cad", "#e07b39", "#2e8b57", "#8e44ad", "#c0392b", "#16a085",
              "#d68910", "#5d6d7e"]
    metrics = [("NDCG@10", "NDCG@10 — accuracy"),
               ("ItemCoverage@10", "Catalog coverage@10 — beyond accuracy")]

    W, H = 1180, 470
    m_left, m_top, m_bottom = 62, 48, 110
    panel_w = (W - m_left - 24) / 2
    panel_h = H - m_top - m_bottom

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'font-family="Segoe UI, Arial, sans-serif">',
             f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
             f'<text x="{W/2}" y="24" text-anchor="middle" font-size="15" font-weight="600" '
             f'fill="#0b3d66">Frozen temporal leave-one-out protocol (ratings ≥ 4, test, k=10)</text>']

    for pi, (metric, title) in enumerate(metrics):
        ox = m_left + pi * (panel_w + 24)
        vals = {}
        for ds in datasets:
            fam = {}
            for m, mm in data[ds].items():
                v = mm.get(metric)
                if v is None:
                    continue
                f = m.split("(")[0].strip()
                fam[f] = max(fam.get(f, -1), v)
            vals[ds] = [fam.get(f) for f in families]
        finite = [v for vs in vals.values() for v in vs if v is not None]
        vmax = (max(finite) if finite else 1.0) * 1.22 or 1.0
        base = m_top + panel_h
        for g in range(5):
            yv = vmax * g / 4
            y = base - panel_h * g / 4
            parts.append(f'<line x1="{ox}" y1="{y:.1f}" x2="{ox+panel_w}" y2="{y:.1f}" '
                         f'stroke="#e3e8ee" stroke-width="1"/>')
            parts.append(f'<text x="{ox-6}" y="{y+4:.1f}" text-anchor="end" font-size="10" '
                         f'fill="#666">{yv:.3f}</text>')
        n = len(families)
        gw = panel_w / n
        bw = gw * 0.7 / max(1, len(datasets))
        for mi, model in enumerate(families):
            for di, ds in enumerate(datasets):
                v = vals[ds][mi] if mi < len(vals[ds]) else None
                if v is None:
                    continue
                h = panel_h * (v / vmax)
                x = ox + mi * gw + gw * 0.15 + di * bw
                y = base - h
                parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw-2:.1f}" '
                             f'height="{h:.1f}" fill="{colors[di % len(colors)]}"/>')
                parts.append(f'<text x="{x+(bw-2)/2:.1f}" y="{y-3:.1f}" text-anchor="middle" '
                             f'font-size="8" fill="#333">{v:.3f}</text>')
            label = model if len(model) <= 12 else model[:11] + "…"
            parts.append(f'<text x="{ox+mi*gw+gw/2:.1f}" y="{base+15}" text-anchor="middle" '
                         f'font-size="9.5" fill="#333">{label}</text>')
        parts.append(f'<text x="{ox+panel_w/2}" y="{m_top-14}" text-anchor="middle" font-size="12.5" '
                     f'font-weight="600" fill="#0b5cad">{title}</text>')

    lx = m_left
    for di, ds in enumerate(datasets):
        parts.append(f'<rect x="{lx}" y="{H-32}" width="12" height="12" '
                     f'fill="{colors[di % len(colors)]}"/>')
        parts.append(f'<text x="{lx+17}" y="{H-22}" font-size="11" fill="#333">{ds}</text>')
        lx += 120
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")
    print(f"chart saved -> {path}")


# --------------------------------------------------------------------------- #
def pareto_svg(debias, path):
    """Accuracy (NDCG@10) vs popularity bias (AvgPop@10) for the CDR sweep."""
    series = []
    for (ds, model), raw in sorted(debias.items()):
        blk = raw["operators"].get("cdr")
        if not blk:
            continue
        pts = [(r["AveragePopularity@10"], r["NDCG@10"], r["lambda"])
               for r in blk["sweep"] if r.get("AveragePopularity@10") is not None]
        if pts:
            series.append((f"{ds} / {model}", pts))
    if not series:
        return
    W, H = 760, 520
    ml, mr, mt, mb = 78, 28, 54, 70
    pw, ph = W - ml - mr, H - mt - mb
    xs = [p[0] for _, pts in series for p in pts]
    ys = [p[1] for _, pts in series for p in pts]
    xmin, xmax = min(xs) * 0.9, max(xs) * 1.05
    ymin, ymax = max(0.0, min(ys) * 0.85), max(ys) * 1.08
    def X(v): return ml + (v - xmin) / (xmax - xmin) * pw
    def Y(v): return mt + ph - (v - ymin) / (ymax - ymin) * ph
    colors = ["#0b5cad", "#e07b39", "#2e8b57", "#8e44ad"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'font-family="Segoe UI, Arial, sans-serif">',
             f'<rect width="{W}" height="{H}" fill="white"/>',
             f'<text x="{W/2}" y="24" text-anchor="middle" font-size="14" font-weight="600" '
             f'fill="#0b3d66">CDR accuracy ↔ popularity-bias frontier (λ sweep)</text>']
    for g in range(5):
        yv = ymin + (ymax - ymin) * g / 4
        y = Y(yv)
        parts.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{ml+pw}" y2="{y:.1f}" stroke="#e3e8ee"/>')
        parts.append(f'<text x="{ml-6}" y="{y+4:.1f}" text-anchor="end" font-size="10" fill="#666">{yv:.4f}</text>')
        xv = xmin + (xmax - xmin) * g / 4
        x = X(xv)
        parts.append(f'<text x="{x:.1f}" y="{mt+ph+18}" text-anchor="middle" font-size="10" fill="#666">{xv:.0f}</text>')
    for si, (label, pts) in enumerate(series):
        c = colors[si % len(colors)]
        sx = sorted(pts)
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(p[0]):.1f},{Y(p[1]):.1f}" for i, p in enumerate(sx))
        parts.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2"/>')
        for px, py, lam in sx:
            parts.append(f'<circle cx="{X(px):.1f}" cy="{Y(py):.1f}" r="3.5" fill="{c}"/>')
            if lam in (0.0, 0.1, 0.3, 1.0):
                parts.append(f'<text x="{X(px)+5:.1f}" y="{Y(py)-5:.1f}" font-size="9" fill="{c}">λ={lam:g}</text>')
        lx = ml + 12 + (si % 2) * 360
        ly = mt + ph - 14 - (si // 2) * 18
        parts.append(f'<rect x="{lx}" y="{ly-9}" width="10" height="10" fill="{c}"/>')
        parts.append(f'<text x="{lx+14}" y="{ly}" font-size="11" fill="#333">{label}</text>')
    parts.append(f'<text x="{ml+pw/2}" y="{H-16}" text-anchor="middle" font-size="12" fill="#333">'
                 f'AveragePopularity@10 (lower = less bias)  →</text>')
    parts.append(f'<text x="16" y="{mt+ph/2}" transform="rotate(-90 16 {mt+ph/2})" '
                 f'text-anchor="middle" font-size="12" fill="#333">NDCG@10</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")
    print("chart saved ->", path)


# --------------------------------------------------------------------------- #
def clean_variants(merged):
    """Collapse default / best-ckpt / tuned variants of the same model.

    Preferred row per family: the *tuned* result. A non-tuned row is kept only
    when it is strictly better on NDCG@10 than the tuned one -- that is the
    honest 'tuning hurt this model' case (BERT4Rec) -- and is relabelled
    '(default run)'. All other redundant rows are dropped.
    """
    out = {}
    for ds, models in merged.items():
        families = {}
        for name, vals in models.items():
            fam = name.split("(")[0].strip()
            families.setdefault(fam, []).append((name, vals))
        clean = {}
        for fam, variants in families.items():
            tuned = [v for v in variants if "(tuned)" in v[0]]
            if tuned:
                chosen = tuned[0]
                clean[chosen[0]] = chosen[1]
                best_ndcg = chosen[1].get("NDCG@10") or 0.0
                for name, vals in variants:
                    if "(tuned)" in name:
                        continue
                    if (vals.get("NDCG@10") or 0.0) > best_ndcg + 1e-9:
                        clean[f"{fam} (default run)"] = vals
            else:
                # no tuned result: prefer a checkpoint/default row over nothing
                pref = next((v for v in variants if "(best ckpt)" in v[0]), variants[0])
                clean[pref[0]] = pref[1]
        out[ds] = clean
    return out


def main():
    merged = {}
    for src in (load_baselines(), load_deep(), load_checkpoint_evals(), load_tuned()):
        for ds, models in src.items():
            merged.setdefault(ds, {}).update(models)
    merged = clean_variants(merged)

    debias = load_debias()

    md = ["# Unified results — frozen temporal leave-one-out protocol", "",
          "All numbers: test split, k=10, ratings ≥ 4, full ranking, seen items masked.",
          ""]
    md += ["## Table 1. Accuracy", "", table_accuracy(merged), ""]
    md += ["## Table 2. Beyond accuracy", "", table_beyond(merged), ""]

    ms_md = load_multiseed()
    if ms_md:
        md += ["## Table 3. Deep models across 3 seeds (mean ± std, validation-selected config)",
               "", ms_md, ""]

    sig_md = load_significance()
    if sig_md:
        md += ["## Table 4. Paired bootstrap: deep models vs each other (3-seed per-user metrics, 10,000 resamples)",
               "", sig_md, ""]

    rat_md = load_ratings()
    if rat_md:
        md += ["## Table 5. Rating prediction — MAE / RMSE (secondary explicit-feedback track, all ratings 1–5)",
               "", "Separate track, NOT comparable with the ranking tables above:",
               "all ratings retained, same per-user temporal split, MAE/RMSE on test.",
               "", rat_md, ""]

    tuning_md = table_tuning_summary()
    if tuning_md:
        md += ["## Table 6. Hyper-parameter search (selection on validation only)",
               "", tuning_md, ""]

    if debias:
        md += ["## Table 7. CDR debiasing — λ selected on VALIDATION, test evaluated once",
               "", "Do-no-harm rule: largest λ with ≤1% NDCG loss **on validation**; "
               "only that λ is evaluated on test. All Δ/p-values are on test.",
               "", table_debias(debias), ""]
        md += ["## Table 8. λ sweep on VALIDATION (accuracy ↔ bias frontier)",
               "", "The sweep is computed on the validation split (where λ is "
               "selected); the test split is not used to choose λ.",
               "", table_sweep(debias, "cdr"), ""]

    tmpl = load_template_table()
    if tmpl:
        md += ["## Table 9. Template-required comparison (Section IV): MAE / RMSE / Precision@10",
               "", "MAE/RMSE: explicit rating track (all ratings 1–5); "
               "Precision@10: implicit ranking track (ratings ≥ 4). "
               "Both use the same per-user temporal leave-one-out.",
               "", tmpl, ""]

    bms = load_baseline_multiseed()
    if bms:
        md += ["## Table 10. Classical baselines across 3 seeds (mean ± std, ML-100K)",
               "", bms, ""]

    ml1m = load_ml1m_reduced()
    if ml1m:
        md += ["## Table 11. ML-1M deep baselines — up to 3 seeds (budgets stated per row)",
               "", "LightGCN trained 25 epochs; SASRec 5 epochs (reduced budget). "
               "No ML-1M hyperparameter search was performed: configs were "
               "transferred from ML-100K validation. Budgets differ, so the two "
               "rows are not a like-for-like model comparison.",
               "", ml1m, ""]

    report_text = "\n".join(md)
    (BASE / "recsys_all_results.md").write_text(report_text, encoding="utf-8")
    print("tables ->", BASE / "recsys_all_results.md")

    # inject the generated tables into the narrative report
    rp = BASE / "recsys_deep_eval_report.md"
    if rp.exists():
        txt = rp.read_text(encoding="utf-8")
        if "<!-- TABLES:START -->" in txt and "<!-- TABLES:END -->" in txt:
            head, rest = txt.split("<!-- TABLES:START -->", 1)
            _, tail = rest.split("<!-- TABLES:END -->", 1)
            injected = (head + "<!-- TABLES:START -->\n" + report_text +
                        "\n<!-- TABLES:END -->" + tail)
            rp.write_text(injected, encoding="utf-8")
            print("tables injected ->", rp)

    if merged:
        svg_chart(merged, BASE / "recsys_combined.svg")
    pareto_svg(debias, BASE / "debias_pareto.svg")

    print("\n=== ACCURACY ===")
    print(table_accuracy(merged))
    print("\n=== BEYOND ACCURACY ===")
    print(table_beyond(merged))


if __name__ == "__main__":
    main()
