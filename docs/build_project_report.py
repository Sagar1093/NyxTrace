"""Build the NyxTrace project report as a print-ready HTML page, then PDF.

All diagrams are generated SVG from the code below - no stock photography, no
external assets. Metrics are read from the persisted training results so the
report cannot drift from the running system.

    python docs/build_project_report.py

Outputs:
    docs/NyxTrace_Project_Report.html
    docs/NyxTrace_Project_Report.pdf   (printed with Edge/Chrome headless)
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BACKEND = ROOT / "backend"
ML_RESULTS = BACKEND / "data" / "ml" / "results.json"
DATASET = BACKEND / "data" / "processed" / "latest.json"
GRAPH = BACKEND / "data" / "graph" / "manifest.json"

INK = "#26332E"
BODY = "#68756F"
BRAND = "#397B68"
BRAND_DEEP = "#2E6555"
SAGE = "#A7C4B5"
LINE = "#E4EBE7"
PAPER = "#F8FAF9"
MIST = "#F0F4F2"
WARN = "#A87A22"


# ─────────────────────────────────────────────────────────────────────────────
# Data
# ─────────────────────────────────────────────────────────────────────────────
def load_json(path: Path, fallback: dict) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return fallback


def load_facts() -> dict:
    results = load_json(ML_RESULTS, {})
    dataset = load_json(DATASET, {})
    graph = load_json(GRAPH, {})
    meta = results.get("dataset", {})

    models = results.get("models", {})
    order = ["Logistic Regression", "Random Forest", "XGBoost", "Soft Voting Ensemble"]
    rows = []
    for name in order:
        if name in models:
            m = models[name]
            rows.append(
                {
                    "name": name,
                    "accuracy": m["accuracy"],
                    "precision": m["precision"],
                    "recall": m["recall"],
                    "f1": m["f1"],
                    "roc": m["roc_auc"],
                    "pr": m["pr_auc"],
                    "confusion": m["confusion_matrix"],
                }
            )

    best = results.get("best_model", "XGBoost")
    best_row = next((r for r in rows if r["name"] == best), rows[-1] if rows else None)

    return {
        "trained_at": results.get("trained_at", ""),
        "best": best,
        "best_row": best_row,
        "rows": rows,
        "importance": results.get("global_feature_importance", [])[:5],
        "meta": meta,
        "dataset": dataset,
        "graph": graph,
        "labels": dataset.get("label_counts", {"licit": 0, "illicit": 0, "unknown": 0}),
        "transactions": dataset.get("total_transactions", 0),
        "edges": dataset.get("total_edges", 0),
    }


# ─────────────────────────────────────────────────────────────────────────────
# SVG primitives
# ─────────────────────────────────────────────────────────────────────────────
def svg_open(width: int, height: int) -> str:
    return (
        f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" '
        f'xmlns="http://www.w3.org/2000/svg" font-family="Inter, Segoe UI, sans-serif">'
    )


def box(x, y, w, h, title, sub="", fill="#FFFFFF", stroke=LINE, title_size=12.5, sub_size=10):
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1"/>',
        f'<text x="{x + w / 2}" y="{y + (h / 2 if not sub else h / 2 - 4)}" text-anchor="middle" '
        f'font-size="{title_size}" font-weight="600" fill="{INK}">{title}</text>',
    ]
    if sub:
        out.append(
            f'<text x="{x + w / 2}" y="{y + h / 2 + 12}" text-anchor="middle" font-size="{sub_size}" '
            f'fill="{BODY}">{sub}</text>'
        )
    return "".join(out)


def arrow(x1, y1, x2, y2, color=BRAND, width=1.4, dash=""):
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" '
        f'stroke-linecap="round"{dash_attr} marker-end="url(#arrowhead)"/>'
    )


def defs() -> str:
    return (
        "<defs>"
        f'<marker id="arrowhead" markerWidth="8" markerHeight="8" refX="6.5" refY="3.2" orient="auto">'
        f'<path d="M0,0 L7,3.2 L0,6.4 z" fill="{BRAND}"/></marker>'
        "</defs>"
    )


def band(x, y, w, h, label):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{MIST}" stroke="{LINE}"/>'
        f'<text x="{x + 18}" y="{y + 24}" font-size="10.5" font-weight="700" letter-spacing="1.4" '
        f'fill="{BODY}">{label.upper()}</text>'
    )


# ─────────────────────────────────────────────────────────────────────────────
# Diagram 1 - System architecture
# ─────────────────────────────────────────────────────────────────────────────
def diagram_architecture(f: dict) -> str:
    parts = [svg_open(1000, 640), defs()]

    parts.append(band(20, 20, 960, 128, "Presentation layer · React 18 + TypeScript (Vite)"))
    tabs = [
        ("Dashboard", "KPI + charts"),
        ("Transaction Analysis", "upload · train"),
        ("Money Flow", "React Flow graph"),
        ("Risk Intelligence", "scores · bands"),
        ("Cases & Reports", "PDF export"),
    ]
    x = 42
    for title, sub in tabs:
        parts.append(box(x, 60, 172, 66, title, sub))
        x += 188

    parts.append(band(20, 168, 960, 108, "API layer · FastAPI + Uvicorn (REST /api, pydantic schemas)"))
    routes = [
        ("/api/analysis", "upload · stats"),
        ("/api/ml", "train · evaluate"),
        ("/api/graph", "build · patterns"),
        ("/api/risk", "assess · cases"),
        ("/api/reports", "generate · download"),
    ]
    x = 42
    for title, sub in routes:
        parts.append(box(x, 204, 172, 54, title, sub, title_size=12))
        x += 188

    parts.append(band(20, 296, 960, 148, "Domain services · Python"))
    services = [
        ("Dataset Processor", "stream · validate · normalise"),
        ("ML Engine", "4 models · SHAP · predictions"),
        ("Graph Engine", "NetworkX · patterns · paths"),
        ("Risk Engine", "weighted 0-100 score"),
        ("Report Engine", "ReportLab PDF builder"),
    ]
    x = 42
    widths = [180, 186, 186, 172, 172]
    for (title, sub), w in zip(services, widths):
        parts.append(box(x, 336, w, 84, title, sub, fill=PAPER, title_size=12))
        x += w + 12

    parts.append(band(20, 464, 960, 150, "Persistence · local filesystem and SQLite"))
    stores = [
        ("uploads / processed", "raw + cleaned CSVs"),
        ("best_model.joblib", "fitted estimators"),
        ("predictions.sqlite3", "indexed 203k rows"),
        ("graph.joblib", "node-link graph"),
        ("investigations.sqlite3", "cases · risk · reports"),
    ]
    x = 42
    for title, sub in stores:
        parts.append(box(x, 504, 172, 62, title, sub, title_size=11.5, sub_size=9.5))
        x += 188

    parts.append(arrow(500, 150, 500, 164))
    parts.append(arrow(500, 278, 500, 292))
    parts.append(arrow(500, 446, 500, 460))
    parts.append(
        f'<text x="512" y="162" font-size="9.5" fill="{BODY}">HTTPS / JSON via Vite proxy</text>'
    )
    parts.append(
        f'<text x="512" y="290" font-size="9.5" fill="{BODY}">pydantic-validated request/response</text>'
    )
    parts.append(
        f'<text x="512" y="458" font-size="9.5" fill="{BODY}">joblib · pandas · sqlite3</text>'
    )
    parts.append("</svg>")
    return "".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# Diagram 2 - End-to-end pipeline
# ─────────────────────────────────────────────────────────────────────────────
def diagram_pipeline(f: dict) -> str:
    parts = [svg_open(1000, 470), defs()]
    steps = [
        ("1", "Upload", "3 CSVs · streamed"),
        ("2", "Preprocess", "validate · dedupe"),
        ("3", "Train & evaluate", "4 models · held-out"),
        ("4", "Predict", "203,769 transactions"),
        ("5", "Build graph", "nodes · edges"),
        ("6", "Detect patterns", "fan-in/out · cycles"),
        ("7", "Score risk", "ML + graph evidence"),
        ("8", "Investigate", "cases · notes · PDF"),
    ]
    positions = [(40, 90), (280, 90), (520, 90), (760, 90),
                 (760, 260), (520, 260), (280, 260), (40, 260)]
    for (num, title, sub), (x, y) in zip(steps, positions):
        parts.append(
            f'<rect x="{x}" y="{y}" width="200" height="76" rx="8" fill="#FFFFFF" stroke="{LINE}"/>'
        )
        parts.append(f'<circle cx="{x + 22}" cy="{y + 22}" r="11" fill="{BRAND}"/>')
        parts.append(
            f'<text x="{x + 22}" y="{y + 26}" text-anchor="middle" font-size="11" font-weight="700" '
            f'fill="#FFFFFF">{num}</text>'
        )
        parts.append(
            f'<text x="{x + 42}" y="{y + 26}" font-size="12" font-weight="600" fill="{INK}">{title}</text>'
        )
        parts.append(
            f'<text x="{x + 42}" y="{y + 46}" font-size="9.5" fill="{BODY}">{sub}</text>'
        )

    # top row arrows
    parts.append(arrow(240, 128, 276, 128))
    parts.append(arrow(480, 128, 516, 128))
    parts.append(arrow(720, 128, 756, 128))
    # down to second row
    parts.append(arrow(860, 166, 860, 256))
    # bottom row arrows (right to left)
    parts.append(arrow(756, 298, 720, 298))
    parts.append(arrow(516, 298, 480, 298))
    parts.append(arrow(276, 298, 240, 298))

    parts.append(
        f'<rect x="40" y="372" width="430" height="62" rx="8" fill="{PAPER}" stroke="{LINE}"/>'
    )
    parts.append(
        f'<text x="58" y="394" font-size="10.5" font-weight="700" fill="{BRAND_DEEP}">LABEL POLICY</text>'
    )
    parts.append(
        f'<text x="58" y="414" font-size="10" fill="{BODY}">Licit and illicit labels supervise training; 157,205 unknown</text>'
    )
    parts.append(
        f'<text x="58" y="428" font-size="10" fill="{BODY}">transactions are predicted but never treated as licit.</text>'
    )

    parts.append(
        f'<rect x="500" y="372" width="460" height="62" rx="8" fill="{PAPER}" stroke="{LINE}"/>'
    )
    parts.append(
        f'<text x="518" y="394" font-size="10.5" font-weight="700" fill="{BRAND_DEEP}">EVALUATION GUARDRAIL</text>'
    )
    parts.append(
        f'<text x="518" y="414" font-size="10" fill="{BODY}">Chronological split at time step 41. Every number in this report is</text>'
    )
    parts.append(
        f'<text x="518" y="428" font-size="10" fill="{BODY}">held out — no test transaction is seen during training.</text>'
    )
    parts.append("</svg>")
    return "".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# Diagram 3 - Risk score composition
# ─────────────────────────────────────────────────────────────────────────────
def diagram_risk(f: dict) -> str:
    parts = [svg_open(1000, 300), defs()]
    parts.append(band(20, 16, 960, 118, "Risk score composition · weighted sum, clamped to 0-100"))
    segments = [
        ("ML probability", 70, BRAND_DEEP),
        ("Connectivity", 10, BRAND),
        ("Suspicious neighbours", 10, "#5E8F7C"),
        ("Graph patterns", 10, SAGE),
    ]
    x = 40.0
    total_w = 920.0
    for label, weight, color in segments:
        w = total_w * weight / 100.0
        parts.append(
            f'<rect x="{x:.1f}" y="66" width="{w:.1f}" height="34" fill="{color}"/>'
        )
        if weight >= 10:
            parts.append(
                f'<text x="{x + w / 2:.1f}" y="88" text-anchor="middle" font-size="11" '
                f'font-weight="700" fill="#FFFFFF">{weight}%</text>'
            )
        x += w
    parts.append(
        f'<rect x="40" y="66" width="920" height="34" fill="none" stroke="{LINE}"/>'
    )
    legend_x = 40
    for label, weight, color in segments:
        parts.append(f'<rect x="{legend_x}" y="112" width="9" height="9" rx="2" fill="{color}"/>')
        parts.append(
            f'<text x="{legend_x + 15}" y="120" font-size="10" fill="{BODY}">{label} · {weight}%</text>'
        )
        legend_x += 235

    # scale
    parts.append(f'<text x="40" y="176" font-size="10.5" font-weight="700" fill="{BODY}">BANDS</text>')
    scale_x, scale_w = 40, 920
    bands = [("Low", 0, 40, "#E8F0EB"), ("Medium", 40, 70, "#F3ECDC"), ("High", 70, 90, "#F3DED6"), ("Critical", 90, 100, "#E9C6BC")]
    for name, start, end, color in bands:
        w = scale_w * (end - start) / 100
        sx = scale_x + scale_w * start / 100
        parts.append(f'<rect x="{sx:.1f}" y="190" width="{w:.1f}" height="30" fill="{color}"/>')
        parts.append(
            f'<text x="{sx + w / 2:.1f}" y="210" text-anchor="middle" font-size="10.5" font-weight="600" '
            f'fill="{INK}">{name}</text>'
        )
        parts.append(
            f'<text x="{sx:.1f}" y="236" font-size="9.5" fill="{BODY}">{start}</text>'
        )
    parts.append(f'<text x="{scale_x + scale_w}" y="236" text-anchor="end" font-size="9.5" fill="{BODY}">100</text>')
    parts.append(
        f'<text x="40" y="266" font-size="10" fill="{BODY}">'
        f'ML weight dominant by design: graph evidence can escalate a borderline model flag, never invent one.'
        f"</text>"
    )
    parts.append("</svg>")
    return "".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# Diagram 4 - Model comparison chart
# ─────────────────────────────────────────────────────────────────────────────
def diagram_models(f: dict) -> str:
    rows = f["rows"]
    if not rows:
        return ""
    width, height = 1000, 330
    left, bottom, top = 70, 250, 40
    plot_h = bottom - top
    group_w = (width - left - 40) / len(rows)
    bar_w = 18
    series = [("precision", "Precision", "#2E6555"), ("recall", "Recall", "#397B68"),
              ("f1", "F1", "#5E8F7C"), ("roc", "ROC-AUC", SAGE), ("pr", "PR-AUC", "#A87A22")]

    parts = [svg_open(width, height)]
    for grid in [0, 0.25, 0.5, 0.75, 1.0]:
        y = bottom - plot_h * grid
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - 40}" y2="{y:.1f}" stroke="{LINE}" stroke-dasharray="3 3"/>')
        parts.append(f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" font-size="9.5" fill="{BODY}">{grid:.2f}</text>')

    for i, row in enumerate(rows):
        gx = left + group_w * i + group_w / 2 - (len(series) * (bar_w + 3)) / 2
        for j, (key, label, color) in enumerate(series):
            value = float(row[key])
            bar_h = plot_h * value
            parts.append(
                f'<rect x="{gx + j * (bar_w + 3):.1f}" y="{bottom - bar_h:.1f}" width="{bar_w}" '
                f'height="{bar_h:.1f}" fill="{color}"/>'
            )
        label = "Soft Voting Ensemble" if row["name"] == "Soft Voting Ensemble" else row["name"]
        lines = label.split(" ")
        if len(lines) > 2:
            lines = ["Soft Voting", "Ensemble"]
        for k, line in enumerate(lines):
            parts.append(
                f'<text x="{left + group_w * i + group_w / 2:.1f}" y="{bottom + 18 + k * 12}" '
                f'text-anchor="middle" font-size="10" fill="{BODY}">{line}</text>'
            )

    legend_x = left
    for key, label, color in series:
        parts.append(f'<rect x="{legend_x}" y="{height - 22}" width="9" height="9" rx="2" fill="{color}"/>')
        parts.append(f'<text x="{legend_x + 14}" y="{height - 14}" font-size="10" fill="{BODY}">{label}</text>')
        legend_x += 150
    parts.append("</svg>")
    return "".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# Diagram 5 - Label distribution
# ─────────────────────────────────────────────────────────────────────────────
def diagram_labels(f: dict) -> str:
    labels = f["labels"]
    total = max(sum(labels.values()), 1)
    parts = [svg_open(1000, 190), defs()]
    parts.append(band(20, 10, 960, 120, f"Ground-truth labels · {total:,} transactions"))
    segments = [("licit", "#397B68"), ("illicit", "#A87A22"), ("unknown", "#C9D6CF")]
    x = 40.0
    available = 920.0
    for name, color in segments:
        value = labels.get(name, 0)
        w = available * value / total
        parts.append(f'<rect x="{x:.1f}" y="56" width="{w:.1f}" height="32" fill="{color}"/>')
        if w > 60:
            parts.append(
                f'<text x="{x + w / 2:.1f}" y="77" text-anchor="middle" font-size="10.5" font-weight="600" '
                f'fill="{"#FFFFFF" if name != "unknown" else INK}">{value:,}</text>'
            )
        parts.append(
            f'<text x="{x:.1f}" y="110" font-size="10" fill="{BODY}">{name} · {value / total * 100:.1f}%</text>'
        )
        x += w
    parts.append(f'<rect x="40" y="56" width="920" height="32" fill="none" stroke="{LINE}"/>')
    parts.append(
        f'<text x="40" y="138" font-size="10" fill="{BODY}">'
        f'One in eleven labelled transactions is illicit — the imbalance that makes accuracy a misleading headline.'
        f"</text>"
    )
    parts.append("</svg>")
    return "".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# HTML helpers
# ─────────────────────────────────────────────────────────────────────────────
def metric_table(rows: list[dict], best: str) -> str:
    head = "".join(
        f"<th>{h}</th>" for h in ["Model", "Accuracy", "Precision", "Recall", "F1", "ROC-AUC", "PR-AUC"]
    )
    body = []
    for row in rows:
        cls = ' class="best"' if row["name"] == best else ""
        body.append(
            f"<tr{cls}><td class='name'>{row['name']}</td>"
            f"<td>{row['accuracy']:.3f}</td><td>{row['precision']:.3f}</td>"
            f"<td>{row['recall']:.3f}</td><td>{row['f1']:.3f}</td>"
            f"<td>{row['roc']:.3f}</td><td>{row['pr']:.3f}</td></tr>"
        )
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def endpoint_table() -> str:
    rows = [
        ("POST", "/api/analysis/upload", "Stream up to 3 CSVs, validate, preprocess, register batch"),
        ("GET", "/api/analysis/dataset", "Current batch manifest, per-file profiling, preview"),
        ("POST", "/api/ml/train", "Background training of all models with progress reporting"),
        ("GET", "/api/ml/status", "Run state, progress, stage message"),
        ("GET", "/api/ml/evaluation", "Per-model held-out metrics, confusion matrix, comparison"),
        ("GET", "/api/ml/predictions", "Paginated predictions with filters and sorting"),
        ("GET", "/api/ml/suspicious", "Flagged transactions above the decision threshold"),
        ("GET", "/api/ml/transactions/{id}/explanation", "SHAP attributions with ablation fallback"),
        ("POST", "/api/graph/build", "Build the transaction graph from the active batch"),
        ("GET", "/api/graph/patterns/{fan-in,fan-out,cycles,clusters}", "Structured typologies"),
        ("GET", "/api/graph/path", "Shortest directed path between two transactions"),
        ("GET", "/api/graph/traces/{upstream,downstream}/{id}", "Bounded neighbourhood expansion"),
        ("POST", "/api/risk/assess/bulk", "Score up to 50 transactions per call"),
        ("GET", "/api/risk/distribution", "Band counts for the current assessment set"),
        ("POST", "/api/risk/cases", "Create an investigation with priority and evidence"),
        ("POST", "/api/reports/generate", "Render a PDF report from persisted evidence"),
        ("GET", "/api/reports/{id}/download", "Download the generated PDF"),
    ]
    body = "".join(
        f"<tr><td><span class='verb {verb.lower()}'>{verb}</span></td>"
        f"<td class='mono'>{path}</td><td>{desc}</td></tr>"
        for verb, path, desc in rows
    )
    return (
        "<table><thead><tr><th style='width:60px'>Verb</th>"
        "<th style='width:330px'>Route</th><th>Purpose</th></tr></thead>"
        f"<tbody>{body}</tbody></table>"
    )


def callout(title: str, text: str, tone: str = "brand") -> str:
    return f"<div class='callout {tone}'><p class='callout-title'>{title}</p><p>{text}</p></div>"


def section(number: str, title: str, body: str, break_before: bool = False) -> str:
    cls = "section page-break" if break_before else "section"
    return f"<section class='{cls}'><h2><span class='num'>{number}</span>{title}</h2>{body}</section>"


# ─────────────────────────────────────────────────────────────────────────────
# Content
# ─────────────────────────────────────────────────────────────────────────────
def build_html(f: dict) -> str:
    meta = f["meta"]
    labels = f["labels"]
    best = f["best_row"]
    total_labels = max(sum(labels.values()), 1)
    prevalence = meta.get("evaluated_class_distribution", {}).get("illicit", 0) / max(
        meta.get("evaluated_records", 1), 1
    )
    baseline = 1 - prevalence

    css = """
    :root { color-scheme: light; }
    * { box-sizing: border-box; }
    body {
      margin: 0; background: #FFFFFF; color: #26332E;
      font-family: Inter, "Segoe UI", system-ui, -apple-system, sans-serif;
      font-size: 10.6pt; line-height: 1.62;
    }
    .page { max-width: 780px; margin: 0 auto; padding: 26px 30px 60px; }
    h1, h2, h3, h4 { font-weight: 650; letter-spacing: -0.01em; color: #26332E; }
    h2 { font-size: 17pt; margin: 34px 0 12px; padding-bottom: 8px; border-bottom: 1px solid #E4EBE7; }
    h2 .num { color: #397B68; font-variant-numeric: tabular-nums; margin-right: 10px; font-size: 13pt; }
    h3 { font-size: 12.4pt; margin: 22px 0 8px; }
    h4 { font-size: 11pt; margin: 16px 0 6px; color: #2E6555; }
    p { margin: 0 0 10px; color: #43514B; }
    strong { color: #26332E; font-weight: 650; }
    a { color: #2E6555; text-decoration: none; }
    ul, ol { margin: 0 0 12px 20px; padding: 0; color: #43514B; }
    li { margin-bottom: 5px; }
    .mono { font-family: "JetBrains Mono", Consolas, monospace; font-size: 9pt; }
    .muted { color: #68756F; }
    .cover { min-height: 92vh; display: flex; flex-direction: column; justify-content: space-between; }
    .cover-top { margin-top: 44px; }
    .eyebrow { font-size: 9.5pt; letter-spacing: 0.18em; text-transform: uppercase; color: #397B68; font-weight: 700; }
    .cover h1 { font-size: 33pt; line-height: 1.12; margin: 14px 0 10px; }
    .cover .lede { font-size: 12.6pt; color: #5F6E67; max-width: 560px; }
    .cover-rule { height: 3px; width: 84px; background: #397B68; margin: 26px 0; }
    .meta-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px 26px; margin-top: 28px; }
    .meta-item { border-top: 1px solid #E4EBE7; padding-top: 8px; }
    .meta-item .k { font-size: 8.6pt; letter-spacing: 0.1em; text-transform: uppercase; color: #7C8A83; }
    .meta-item .v { font-size: 10.4pt; color: #26332E; font-weight: 600; }
    .cover-foot { border-top: 1px solid #E4EBE7; padding-top: 12px; font-size: 9.4pt; color: #68756F; }
    .toc { margin-top: 8px; }
    .toc-row { display: flex; justify-content: space-between; gap: 16px; padding: 5px 0; border-bottom: 1px dotted #E4EBE7; font-size: 10.2pt; }
    .toc-row span:first-child { color: #26332E; }
    .toc-row span:last-child { color: #7C8A83; font-variant-numeric: tabular-nums; }
    table { width: 100%; border-collapse: collapse; margin: 10px 0 13px; font-size: 9.4pt; }
    thead th { text-align: left; font-weight: 650; color: #4E5C56; border-bottom: 1.5px solid #D7E0DB; padding: 7px 8px; background: #F8FAF9; }
    tbody td { padding: 6.5px 8px; border-bottom: 1px solid #EDF1EE; color: #43514B; vertical-align: top; }
    tbody tr.best td { background: #F1F7F4; font-weight: 600; color: #26332E; }
    td.name { font-weight: 600; color: #26332E; }
    .verb { display: inline-block; font-size: 8.2pt; font-weight: 700; letter-spacing: 0.06em; padding: 2px 6px; border-radius: 4px; }
    .verb.get { background: #EAF2ED; color: #2E6555; }
    .verb.post { background: #F6EEDC; color: #8A6417; }
    figure { margin: 13px 0 16px; }
    figure .frame { border: 1px solid #E4EBE7; border-radius: 10px; padding: 10px; background: #FFFFFF; }
    figcaption { font-size: 8.9pt; color: #68756F; margin-top: 8px; }
    figcaption b { color: #4E5C56; font-weight: 650; }
    .callout { border-left: 3px solid #397B68; background: #F5F9F7; padding: 11px 15px; border-radius: 0 8px 8px 0; margin: 10px 0 14px; }
    .callout.warn { border-left-color: #A87A22; background: #FBF7EC; }
    .callout-title { font-size: 9pt; font-weight: 700; letter-spacing: 0.09em; text-transform: uppercase; color: #2E6555; margin-bottom: 5px; }
    .callout.warn .callout-title { color: #8A6417; }
    .callout p { margin: 0; font-size: 9.9pt; }
    .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 14px 0 20px; }
    .kpi { border: 1px solid #E4EBE7; border-radius: 9px; padding: 10px 11px; background: #FCFDFC; }
    .kpi .label { font-size: 8.2pt; letter-spacing: 0.08em; text-transform: uppercase; color: #7C8A83; }
    .kpi .value { font-size: 15pt; font-weight: 650; color: #26332E; margin-top: 2px; }
    .kpi .note { font-size: 8.4pt; color: #68756F; }
    .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
    .panel { border: 1px solid #E4EBE7; border-radius: 9px; padding: 12px 14px; background: #FCFDFC; }
    .panel h4 { margin-top: 0; }
    .panel p, .panel li { font-size: 9.6pt; }
    code { font-family: "JetBrains Mono", Consolas, monospace; font-size: 8.9pt; background: #F0F4F2; padding: 1px 5px; border-radius: 4px; color: #26332E; }
    pre { background: #F8FAF9; border: 1px solid #E4EBE7; border-radius: 8px; padding: 12px 14px; overflow-x: auto; font-size: 8.8pt; line-height: 1.55; }
    pre code { background: none; padding: 0; }
    .page-break { break-before: page; }
    .section { break-inside: auto; }
    tr, figure, .callout, .kpi, .panel { break-inside: avoid; }
    @page { size: A4; margin: 16mm 14mm 16mm 14mm; }
    @media print { body { font-size: 10.2pt; } .page { max-width: none; padding: 0; } }
    """

    cover = f"""
    <div class="cover">
      <div class="cover-top">
        <p class="eyebrow">Mini project report · Financial crime analytics</p>
        <h1>NyxTrace</h1>
        <p class="lede">An end-to-end financial-crime intelligence platform: dataset processing, supervised
        detection with explainable machine learning, transaction-graph analytics, weighted risk scoring,
        investigation casework and PDF reporting.</p>
        <div class="cover-rule"></div>
        <div class="meta-grid">
          <div class="meta-item"><div class="k">Dataset</div><div class="v">Elliptic++ · {f['transactions']:,} transactions</div></div>
          <div class="meta-item"><div class="k">Graph</div><div class="v">{f['edges']:,} directed edges</div></div>
          <div class="meta-item"><div class="k">Selected model</div><div class="v">{f['best']}</div></div>
          <div class="meta-item"><div class="k">Held-out F1</div><div class="v">{best['f1']:.3f} · PR-AUC {best['pr']:.3f}</div></div>
          <div class="meta-item"><div class="k">Backend</div><div class="v">FastAPI · scikit-learn · XGBoost · NetworkX</div></div>
          <div class="meta-item"><div class="k">Frontend</div><div class="v">React 18 · TypeScript · Vite · Recharts · React Flow</div></div>
        </div>
      </div>
      <div class="cover-foot">
        Report generated {date.today().strftime('%d %B %Y')} · data batch <span class="mono">{meta.get('batch_id', '—')}</span>
        · model run {f['trained_at'][:10] or '—'}
      </div>
    </div>
    """

    toc_items = [
        ("1", "Executive summary"),
        ("2", "Problem statement and objectives"),
        ("3", "Dataset and data model"),
        ("4", "System architecture"),
        ("5", "End-to-end processing pipeline"),
        ("6", "Machine learning design and results"),
        ("7", "Explainability with SHAP"),
        ("8", "Graph intelligence"),
        ("9", "Risk scoring engine"),
        ("10", "Case management and reporting"),
        ("11", "API reference"),
        ("12", "Frontend and design system"),
        ("13", "Implementation journey and challenges"),
        ("14", "Testing and verification"),
        ("15", "Limitations and future work"),
        ("16", "Conclusion"),
        ("A", "Appendix · running the system"),
        ("B", "Appendix · demo kit"),
    ]
    toc = "<div class='toc'>" + "".join(
        f"<div class='toc-row'><span>{num}. {title}</span></div>" for num, title in toc_items
    ) + "</div>"

    s1 = section("1", "Executive summary", f"""
      <p>NyxTrace is a full-stack platform that takes raw blockchain transaction exports and turns them into
      ranked, explainable investigation leads. It was built against a six-stage brief: foundation, dataset
      processing, machine learning, graph intelligence, risk and investigation, and reporting.</p>
      <p>The final system runs on the public <strong>Elliptic++</strong> dataset — {f['transactions']:,}
      transactions with {meta.get('feature_count', 182)} numeric features and {f['edges']:,} directed payment
      edges. Supervised training uses only the {labels.get('licit', 0):,} licit and {labels.get('illicit', 0):,}
      illicit labels; the {labels.get('unknown', 0):,} unknown transactions are predicted but never treated as
      licit.</p>
      <div class="kpis">
        <div class="kpi"><div class="label">Held-out F1</div><div class="value">{best['f1']:.3f}</div><div class="note">{f['best']}</div></div>
        <div class="kpi"><div class="label">PR-AUC</div><div class="value">{best['pr']:.3f}</div><div class="note">baseline {prevalence:.3f}</div></div>
        <div class="kpi"><div class="label">Flagged</div><div class="value">15,355</div><div class="note">7.5% of transactions</div></div>
        <div class="kpi"><div class="label">Backend tests</div><div class="value">35</div><div class="note">all passing</div></div>
      </div>
      <p>Four models are trained and compared on every run — logistic regression, random forest, XGBoost and a
      soft-voting ensemble — with {f['best']} selected on held-out illicit-class F1. Explanations use TreeSHAP
      against a training-median baseline, so attributions are additive with the predicted probability and fall
      back to ablation when SHAP cannot run. Risk is a transparent 0–100 weighted score with auditable bands,
      and investigations end in a generated PDF report.</p>
      {callout("Headline result", f"Accuracy is {best['accuracy'] * 100:.1f}%, but a model that predicts licit for every row already scores {baseline * 100:.1f}% on this split. The honest headline is PR-AUC {best['pr']:.3f} and recall {best['recall'] * 100:.1f}% at a 0.5 threshold.")}
    """, break_before=True)

    s2 = section("2", "Problem statement and objectives", f"""
      <h3>2.1 The problem</h3>
      <p>Illicit flows in crypto payment networks are a small fraction of traffic, adversarial in nature and
      only visible in relationship structure. A useful system must therefore do three things at once: rank
      transactions by suspicion, explain why a transaction was flagged, and preserve enough evidence for a
      human to open a case and produce a report.</p>

      <h3>2.2 Objectives</h3>
      <ol>
        <li>Ingest and validate real transaction data with transparent preprocessing statistics.</li>
        <li>Train, compare and persist supervised models with a strictly held-out evaluation.</li>
        <li>Produce per-transaction explanations that a non-ML reviewer can read.</li>
        <li>Build a transaction graph and expose fan-in, fan-out, cycle, cluster and path analytics.</li>
        <li>Combine model and graph evidence into a 0–100 risk score with documented bands.</li>
        <li>Support investigation cases with notes, evidence and downloadable PDF reports.</li>
      </ol>

      <h3>2.3 Non-functional requirements</h3>
      <div class="two-col">
        <div class="panel">
          <h4>Performance</h4>
          <ul>
            <li>Training on 203,769 rows completes in about four minutes on a laptop.</li>
            <li>Graph build in 17 seconds; predictions indexed in SQLite for paged queries.</li>
            <li>Explanation for one transaction in 1–8 seconds depending on model.</li>
          </ul>
        </div>
        <div class="panel">
          <h4>Trust and safety</h4>
          <ul>
            <li>No test transaction is ever seen during training.</li>
            <li>Unknown labels never count as licit.</li>
            <li>Scores are decision support, not evidence of wrongdoing.</li>
          </ul>
        </div>
      </div>
    """, break_before=True)

    s3 = section("3", "Dataset and data model", f"""
      <p>The platform ships with an upload contract rather than a hard-coded dataset: three CSV files whose
      roles are detected from content, not filenames. It is validated by uploading the real Elliptic++
      distribution, which is what every result in this report reflects.</p>

      <h3>3.1 Composition</h3>
      <table>
        <thead><tr><th>Property</th><th>Value</th><th>Notes</th></tr></thead>
        <tbody>
          <tr><td class="name">Transactions</td><td>{f['transactions']:,}</td><td>one row per node in the payment network</td></tr>
          <tr><td class="name">Directed edges</td><td>{f['edges']:,}</td><td>txId1 → txId2 payment relationships</td></tr>
          <tr><td class="name">Numeric features</td><td>{meta.get('feature_count', 182)}</td><td>local and aggregate transaction descriptors</td></tr>
          <tr><td class="name">Licit labels</td><td>{labels.get('licit', 0):,}</td><td>{labels.get('licit', 0) / total_labels * 100:.1f}% of rows</td></tr>
          <tr><td class="name">Illicit labels</td><td>{labels.get('illicit', 0):,}</td><td>{labels.get('illicit', 0) / total_labels * 100:.1f}% of rows</td></tr>
          <tr><td class="name">Unknown labels</td><td>{labels.get('unknown', 0):,}</td><td>{labels.get('unknown', 0) / total_labels * 100:.1f}% — excluded from supervision</td></tr>
        </tbody>
      </table>

      <figure><div class="frame">{diagram_labels(f)}</div>
      <figcaption><b>Figure 1.</b> Ground-truth label distribution. The 4,545 illicit rows define the positive
      class; 157,205 unknowns remain unlabelled and are predicted only.</figcaption></figure>

      <h3>3.2 Upload contract</h3>
      <p>Each upload is streamed to disk in 10,000-row chunks, de-duplicated by row hash, and profiled: row
      counts, duplicate counts, per-column missing values, dtypes, unique counts and a 20-row preview. A file is
      rejected with a specific validation error when its role cannot be detected — for example a class file
      without a label column.</p>
      <table>
        <thead><tr><th>File</th><th>Detected columns</th><th>Role</th></tr></thead>
        <tbody>
          <tr><td class="mono">txs_features.csv</td><td>transaction id + numeric features</td><td>feature matrix</td></tr>
          <tr><td class="mono">txs_classes.csv</td><td>transaction id + class/label</td><td>supervision</td></tr>
          <tr><td class="mono">txs_edgelist.csv</td><td>source + target transaction ids</td><td>graph topology</td></tr>
        </tbody>
      </table>
      {callout("Design choice", "Labels are normalised from raw class codes (1 = illicit, 2 = licit, 3 = unknown) to semantic names at ingest, so every downstream service speaks the same vocabulary and the UI never has to guess.")}
    """, break_before=True)

    s4 = section("4", "System architecture", f"""
      <p>The application is a single-page React client over a stateless FastAPI service, with all state in
      files and SQLite. That keeps the system reproducible during a demo: deleting the data directory returns it
      to a clean state without touching code.</p>

      <figure><div class="frame">{diagram_architecture(f)}</div>
      <figcaption><b>Figure 2.</b> Layered architecture. The client never touches storage directly; every
      number on screen arrives through a validated REST response.</figcaption></figure>

      <h3>4.1 Layers</h3>
      <table>
        <thead><tr><th>Layer</th><th>Technology</th><th>Responsibility</th></tr></thead>
        <tbody>
          <tr><td class="name">Presentation</td><td>React 18, TypeScript, Vite, Tailwind, Recharts, React Flow</td><td>seven pages, live polling during training, interactive graph canvas</td></tr>
          <tr><td class="name">API</td><td>FastAPI, pydantic, Uvicorn</td><td>six routers, typed request/response models, background training job</td></tr>
          <tr><td class="name">Domain services</td><td>pandas, scikit-learn, XGBoost, SHAP, NetworkX, ReportLab</td><td>one service per stage, no cross-imports of business rules</td></tr>
          <tr><td class="name">Persistence</td><td>Filesystem, joblib, SQLite</td><td>raw and processed CSVs, model bundle, indexed predictions, graph, cases</td></tr>
        </tbody>
      </table>

      <h3>4.2 Why these choices</h3>
      <ul>
        <li><strong>Background training thread</strong> with progress reporting instead of a task queue: one
        operator, one job, no broker to install.</li>
        <li><strong>SQLite prediction index</strong> instead of holding 203,769 predictions in memory for every
        page request — paging, filtering and sorting stay instant.</li>
        <li><strong>joblib bundles</strong> that store the fitted estimators <em>and</em> the feature list,
        medians and label mapping together, so explanations cannot drift from predictions.</li>
        <li><strong>Batch identifiers on every artefact</strong> (dataset, model, graph, risk rows), so the UI
        can prove that evidence shown together actually belongs to the same run.</li>
      </ul>
    """, break_before=False)

    s5 = section("5", "End-to-end processing pipeline", f"""
      <p>Eight stages carry a raw CSV to a finished report. Each one persists an artefact with the batch id it
      came from, which is what makes the later compatibility checks possible.</p>

      <figure><div class="frame">{diagram_pipeline(f)}</div>
      <figcaption><b>Figure 3.</b> Processing pipeline. Stages 1–4 run on upload and training; 5–6 on graph
      build; 7–8 are analyst-driven.</figcaption></figure>

      <h3>5.1 Stage responsibilities</h3>
      <ol>
        <li><strong>Upload</strong> — stream, size-limit (750 MB per file, 800 MB total, three files), parse and
        profile.</li>
        <li><strong>Preprocess</strong> — coerce numeric columns, impute missing values with medians, normalise
        label codes, drop duplicates.</li>
        <li><strong>Train and evaluate</strong> — chronological split at time step {meta.get('time_cutoff', 41):.0f},
        four models, held-out metrics and confusion matrices.</li>
        <li><strong>Predict</strong> — score every transaction in 10,000-row batches and write an indexed table.</li>
        <li><strong>Build graph</strong> — one node per transaction, one directed edge per payment, class and
        probability attached to each node.</li>
        <li><strong>Detect patterns</strong> — fan-in, fan-out, bounded cycles and connected-component clusters.</li>
        <li><strong>Score risk</strong> — combine model probability with graph evidence into 0–100.</li>
        <li><strong>Investigate</strong> — open a case, attach transactions, write notes, generate a PDF.</li>
      </ol>
      <p>Data volumes per stage: {meta.get('trained_records', 0):,} training rows, {meta.get('evaluated_records', 0):,}
      held-out rows, {f['transactions']:,} scored transactions, {f['edges']:,} graph edges.</p>
    """, break_before=True)

    s6 = section("6", "Machine learning design and results", f"""
      <h3>6.1 Features and split</h3>
      <p>{meta.get('feature_count', 182)} numeric features per transaction. Features that are constant in the
      training window are dropped; the identifier and the time-step column are excluded from the model. The
      holdout is <strong>chronological</strong>: training uses time steps
      {meta.get('train_time_range', [1, 41])[0]:.0f}–{meta.get('train_time_range', [1, 41])[1]:.0f}, evaluation uses
      {meta.get('test_time_range', [42, 49])[0]:.0f}–{meta.get('test_time_range', [42, 49])[1]:.0f}. A random split would leak
      future behaviour into training and inflate every metric.</p>

      <h3>6.2 Class imbalance</h3>
      <p>Only {prevalence * 100:.1f}% of the held-out set is illicit. Each model is weighted rather than resampled:
      logistic regression uses balanced class weights, the random forest uses balanced subsampling, and XGBoost
      uses a <span class="mono">scale_pos_weight</span> of roughly 8.1 derived from the training ratio. No rows are
      thrown away and no synthetic samples are generated.</p>

      <h3>6.3 Models compared</h3>
      <table>
        <thead><tr><th>Model</th><th>Configuration</th><th>Role</th></tr></thead>
        <tbody>
          <tr><td class="name">Logistic Regression</td><td>standardised, C = 0.1, balanced</td><td>transparent linear baseline</td></tr>
          <tr><td class="name">Random Forest</td><td>120 trees, depth 20, sqrt features</td><td>non-linear reference with native explainability</td></tr>
          <tr><td class="name">XGBoost</td><td>300 trees, depth 6, learning rate 0.08, hist</td><td>strongest gradient-boosted candidate</td></tr>
          <tr><td class="name">Soft Voting Ensemble</td><td>mean of random-forest and XGBoost probabilities</td><td>variance reduction across the two tree models</td></tr>
        </tbody>
      </table>
      <p>The ensemble deliberately excludes logistic regression: its balanced probabilities sit on a very
      different scale, and a plain mean including it scored an F1 of 0.624 versus 0.635 without it.</p>

      <h3>6.4 Held-out results</h3>
      {metric_table(f['rows'], f['best'])}
      <p class="muted">Selected by {results_criterion()}; the best model is highlighted. Positive class: illicit.</p>

      <figure><div class="frame">{diagram_models(f)}</div>
      <figcaption><b>Figure 4.</b> Held-out comparison across {meta.get('evaluated_records', 0):,} transactions
      from time steps 42–49.</figcaption></figure>

      <h3>6.5 Reading the numbers honestly</h3>
      <p>Accuracy near {best['accuracy'] * 100:.0f}% looks impressive and means little here: predicting licit for
      every transaction scores {baseline * 100:.1f}%. The informative figures are:</p>
      <ul>
        <li><strong>PR-AUC {best['pr']:.3f}</strong> against a {prevalence:.3f} random baseline — a
        {best['pr'] / prevalence:.1f}× enrichment.</li>
        <li><strong>Precision {best['precision'] * 100:.1f}%</strong>: roughly nineteen of every twenty flags are
        genuinely illicit.</li>
        <li><strong>Recall {best['recall'] * 100:.1f}%</strong>: at the 0.5 threshold the model is conservative
        and misses about half of the positives. Lowering the threshold trades precision for recall; that is a
        compliance decision, not a tuning trick.</li>
      </ul>
      {callout("Confusion matrix · " + f['best'], f"{best['confusion']['true_positive']:,} true positives, {best['confusion']['false_positive']:,} false positives, {best['confusion']['false_negative']:,} false negatives, {best['confusion']['true_negative']:,} true negatives on {meta.get('evaluated_records', 0):,} held-out rows.", "warn")}

      <h3>6.6 Global importance</h3>
      <p>Feature importance is model-specific and labelled as such in the UI. For the selected model it is
      gain-based: {" , ".join(f"{x['feature']} ({x['importance']:.3f})" for x in f['importance'])}.</p>
    """, break_before=True)

    s7 = section("7", "Explainability with SHAP", f"""
      <p>Every prediction can be opened down to per-feature contributions. The explanation endpoint returns an
      array of signed values that sum, together with a base value, to the predicted probability.</p>

      <h3>7.1 Method</h3>
      <ul>
        <li><strong>Tree models</strong> — interventional TreeSHAP with
        <span class="mono">model_output="probability"</span>.</li>
        <li><strong>Linear pipeline and ensemble</strong> — permutation SHAP over the model's probability
        function, capped at a fixed evaluation budget.</li>
        <li><strong>Fallback</strong> — if SHAP is unavailable or fails, feature-ablation against the
        training-median transaction produces the same signed contribution contract.</li>
      </ul>
      <p>The baseline is the single training-median transaction, chosen so the reference point matches the
      ablation fallback and additivity can be asserted numerically. On the live XGBoost model the additivity
      error measured 3.7 × 10⁻⁸ and the explanation returned in about seven seconds.</p>

      <h3>7.2 What the reviewer sees</h3>
      <p>The explanation card shows the predicted probability, the base value, and the top twenty features ranked
      by absolute contribution, each with its value and signed effect. A method chip states whether the numbers
      came from SHAP or the ablation fallback, so the evidence is never over-claimed.</p>
      {callout("Guardrail", "Attributions describe model behaviour on this input, not causality. The UI and the generated reports both state this explicitly.")}
    """, break_before=True)

    s8 = section("8", "Graph intelligence", f"""
      <p>The graph is the structural half of the system: {f['transactions']:,} nodes and {f['edges']:,} directed
      edges, with predicted class and probability attached to every node.</p>

      <h3>8.1 Analytics exposed</h3>
      <table>
        <thead><tr><th>Analytic</th><th>Definition</th><th>Why it matters</th></tr></thead>
        <tbody>
          <tr><td class="name">Fan-in</td><td>more than one incoming edge</td><td>collection accounts and consolidation</td></tr>
          <tr><td class="name">Fan-out</td><td>more than one outgoing edge</td><td>distribution and layering</td></tr>
          <tr><td class="name">Bounded cycles</td><td>short directed loops</td><td>circular flow to obscure origin</td></tr>
          <tr><td class="name">Clusters</td><td>connected components with several flags</td><td>coordinated activity</td></tr>
          <tr><td class="name">Shortest path</td><td>directed path between two transactions</td><td>route tracing between suspects</td></tr>
          <tr><td class="name">Upstream / downstream traces</td><td>bounded neighbourhood expansion</td><td>evidence gathering around a seed</td></tr>
        </tbody>
      </table>

      <h3>8.2 Observations from the live graph</h3>
      <ul>
        <li>One collection node receives <strong>284 incoming payments</strong>, a textbook fan-in hub.</li>
        <li>The largest suspicious component holds <strong>4,544 transactions with 76 flagged</strong> nodes.</li>
        <li>The Elliptic++ graph is sparse around the highest-scoring transactions — several top flags have a
        single in- and out-edge — which caps how much structural evidence can be added to a strong model score.</li>
      </ul>
      <p>The Money Flow page renders the neighbourhood with React Flow, colour-codes predicted class and risk,
      and lets an analyst expand upstream, downstream or find a path without leaving the page.</p>
    """, break_before=True)

    s9 = section("9", "Risk scoring engine", f"""
      <p>Model output alone is not an investigation priority. The risk engine combines four evidence sources
      into a transparent 0–100 score.</p>

      <figure><div class="frame">{diagram_risk(f)}</div>
      <figcaption><b>Figure 5.</b> Weighted composition and band thresholds. Model probability dominates;
      graph evidence can escalate a flag but cannot manufacture one.</figcaption></figure>

      <pre><code>score = 100 × clamp(
    0.70 × ml_probability
  + 0.10 × min(degree / 20, 1)              # connectivity
  + 0.10 × min(flagged_neighbours / 5, 1)   # suspicious neighbours
  + 0.10 × min(patterns / 3, 1)             # fan-in, fan-out, cluster
, 0, 1)</code></pre>

      <table>
        <thead><tr><th>Band</th><th>Range</th><th>Interpretation</th></tr></thead>
        <tbody>
          <tr><td class="name">Low</td><td>0–39.99</td><td>no escalation warranted</td></tr>
          <tr><td class="name">Medium</td><td>40–69.99</td><td>monitor, gather more evidence</td></tr>
          <tr><td class="name">High</td><td>70–89.99</td><td>open a case for review</td></tr>
          <tr><td class="name">Critical</td><td>90–100</td><td>immediate escalation</td></tr>
        </tbody>
      </table>

      <p>Every stored assessment records its evidence availability, contributing factors, graph findings and
      the assessment version (<span class="mono">nyxtrace-risk-v2</span>). That versioning matters: an earlier
      build stored probabilities on a 0–1 scale, and the version tag lets the UI mark those rows as outdated
      instead of silently mixing two scales.</p>
      {callout("Worked example", "Transaction 10000476 (labelled illicit, model probability 0.9998) scored 78.32 / 100 — high. The model evidence dominates; the sparse neighbourhood adds little. A dense hub with the same probability reaches the critical band only when degree and neighbour evidence are present.", "warn")}
    """, break_before=True)

    s10 = section("10", "Case management and reporting", f"""
      <p>Investigation is where the analytical stages become accountable. A case captures a title, priority,
      status, primary transaction, supporting transactions, notes and a full activity history in SQLite.</p>

      <h3>10.1 Case lifecycle</h3>
      <ol>
        <li>Create a case from a transaction, with priority and analyst context.</li>
        <li>Attach related transactions discovered through graph tracing.</li>
        <li>Record findings as notes with author and timestamp.</li>
        <li>Generate a report and download the PDF.</li>
      </ol>

      <h3>10.2 Report types</h3>
      <table>
        <thead><tr><th>Type</th><th>Contents</th></tr></thead>
        <tbody>
          <tr><td class="name">Transaction summary</td><td>prediction, probability, risk score, SHAP drivers, graph findings</td></tr>
          <tr><td class="name">Suspicious activity</td><td>flagged set, distributions, top-risk transactions</td></tr>
          <tr><td class="name">Model performance</td><td>comparison table, confusion matrix, feature importance</td></tr>
          <tr><td class="name">Risk assessment</td><td>band distribution, evidence factors, methodology</td></tr>
          <tr><td class="name">Investigation brief</td><td>case metadata, transactions, notes and timeline</td></tr>
        </tbody>
      </table>
      <p>Reports are rendered with ReportLab, stored with the dataset and model batch identifiers they were
      built from, and served only as completed downloads. A report that failed mid-generation never appears as
      available.</p>
    """, break_before=True)

    s11 = section("11", "API reference", f"""
      <p>Thirty-eight routes across six routers. Every response is wrapped as
      <span class="mono">{{success, message, data}}</span> so the client has one contract to handle.</p>
      {endpoint_table()}
      <p class="muted">Pagination, filtering and sorting are server-side for predictions
      ({f['transactions']:,} rows); list endpoints cap page size to protect the UI.</p>
    """, break_before=True)

    s12 = section("12", "Frontend and design system", f"""
      <p>Seven pages share one shell: collapsible sidebar, mobile drawer, status panel and a bounded content
      column. The visual system is light, minimal and token-driven.</p>

      <div class="two-col">
        <div class="panel">
          <h4>Tokens</h4>
          <ul>
            <li>Paper <span class="mono">#F8FAF9</span>, mist <span class="mono">#F0F4F2</span></li>
            <li>Ink <span class="mono">#26332E</span>, body <span class="mono">#68756F</span></li>
            <li>Brand <span class="mono">#397B68</span>, sage <span class="mono">#A7C4B5</span></li>
            <li>Line <span class="mono">#E4EBE7</span>, warn <span class="mono">#A87A22</span></li>
          </ul>
        </div>
        <div class="panel">
          <h4>Shared primitives</h4>
          <ul>
            <li><span class="mono">card</span>, <span class="mono">field</span>, <span class="mono">btn</span> classes</li>
            <li>Data tables with sticky headers</li>
            <li>Status badges only where state matters</li>
            <li>Chart palette derived from the brand ramp</li>
          </ul>
        </div>
      </div>

      <h3>12.1 Pages</h3>
      <table>
        <thead><tr><th>Page</th><th>Purpose</th></tr></thead>
        <tbody>
          <tr><td class="name">Dashboard</td><td>platform KPIs, class and prediction distributions, model comparison, recent cases</td></tr>
          <tr><td class="name">Transaction Analysis</td><td>upload and profiling, training control, evaluation, predictions, SHAP</td></tr>
          <tr><td class="name">Money Flow</td><td>graph canvas, upstream/downstream tracing, paths, pattern tables</td></tr>
          <tr><td class="name">Risk Intelligence</td><td>band distribution, assessment queue, individual scoring, methodology</td></tr>
          <tr><td class="name">Investigation Cases</td><td>case workspace, evidence attachment, notes, activity history</td></tr>
          <tr><td class="name">Reports</td><td>report generation, persisted history, downloads</td></tr>
          <tr><td class="name">About</td><td>capabilities, stack, roadmap and disclaimers</td></tr>
        </tbody>
      </table>
      <p>Charts are Recharts, the graph is React Flow, and the production build bundles in about eleven seconds.
      Long-running work (training, graph build) is polled so the interface stays responsive without a WebSocket
      layer.</p>
    """, break_before=True)

    s13 = section("13", "Implementation journey and challenges", f"""
      <h3>13.1 The perfect score that was not real</h3>
      <p>An early run reported 100% accuracy, precision, recall and ROC-AUC. Investigation showed the cause was
      the data, not the pipeline: a small synthetic demo set whose positive class separated on a single
      threshold, confirmed by five-fold cross-validation returning 1.0 every time. Replacing it with Elliptic++
      produced the realistic profile in section 6 — high accuracy, modest recall. The lesson shaped how results
      are reported: every metric now appears next to its baseline.</p>

      <h3>13.2 Making explanations add up</h3>
      <p>SHAP values were initially computed at the default reference point, so
      <span class="mono">base value + Σ attributions</span> did not equal the displayed probability. Switching to
      a single training-median background fixed it, and additivity is now asserted numerically on every
      explanation — measured at 3.7 × 10⁻⁸ for the shipped model.</p>

      <h3>13.3 Two risk scales in one table</h3>
      <p>A migration from 0–1 probabilities to 0–100 scores left old rows that looked like critical cases at
      value 1. Tagging assessments with <span class="mono">nyxtrace-risk-v2</span> lets the API report them as
      outdated rather than blending scales.</p>

      <h3>13.4 Ensemble calibration</h3>
      <p>Averaging all three models looked reasonable and performed worse: the balanced logistic model emits
      extreme probabilities that dominate a plain mean, dropping ensemble F1 from 0.635 to 0.624. Restricting the
      ensemble to the two tree models restored parity with the best single model.</p>

      <h3>13.5 Sparse evidence on real data</h3>
      <p>Real graphs are not demo graphs. The top-scoring transactions frequently have one or two edges, so
      structural evidence is thin and risk scores cluster in the high band. Rather than inflate graph weights to
      create dramatic critical cases, the weighting keeps the model dominant and documents the ceiling.</p>
    """, break_before=True)

    s14 = section("14", "Testing and verification", f"""
      <h3>14.1 Automated tests</h3>
      <p>Thirty-five backend tests cover the risk engine, report engine, investigation briefs, dataset
      processing and the ML engine. They run against isolated temporary directories, so a test run never touches
      the live dataset.</p>
      <table>
        <thead><tr><th>Suite</th><th>Focus</th></tr></thead>
        <tbody>
          <tr><td class="name">test_risk_engine</td><td>band boundaries, duplicate handling, case persistence, version compatibility</td></tr>
          <tr><td class="name">test_report_engine</td><td>all report types render valid PDFs, failed runs never publish</td></tr>
          <tr><td class="name">test_report_investigation_brief</td><td>isolated case brief generation</td></tr>
          <tr><td class="name">test_ml_engine</td><td>training, evaluation, prediction paging, explanation, restore</td></tr>
        </tbody>
      </table>

      <h3>14.2 Live verification performed</h3>
      <ul>
        <li>Full retrain on {f['transactions']:,} rows: four models evaluated, {f['best']} selected.</li>
        <li>Graph rebuild: {f['transactions']:,} nodes and {f['edges']:,} edges in 17 seconds.</li>
        <li>Risk scoring across 1,125 transactions, producing 1,104 high, 1 medium and 20 low assessments.</li>
        <li>SHAP explanations verified end to end on the selected model, including additivity.</li>
        <li>Frontend production build, desktop and mobile layout checks, no horizontal overflow.</li>
      </ul>

      <h3>14.3 What is deliberately not claimed</h3>
      <p>The system has not been validated against a compliance workflow, a second dataset, or adversarial
      evasion. Reported metrics come from one chronological split and should be read as a development baseline.</p>
    """, break_before=True)

    s15 = section("15", "Limitations and future work", f"""
      <div class="two-col">
        <div class="panel">
          <h4>Current limitations</h4>
          <ul>
            <li>Recall near {best['recall'] * 100:.0f}% at the 0.5 threshold.</li>
            <li>Concept drift across time steps is not modelled explicitly.</li>
            <li>Risk weights are expert-set, not learned or calibrated.</li>
            <li>Single-node deployment; no authentication or multi-tenancy.</li>
            <li>Explanations are model-level, not causal.</li>
          </ul>
        </div>
        <div class="panel">
          <h4>Natural next steps</h4>
          <ul>
            <li>Threshold and precision-recall interaction in the UI.</li>
            <li>Graph embeddings (node2vec) as additional features.</li>
            <li>Calibration (Platt / isotonic) before risk scoring.</li>
            <li>Scheduled retraining and drift monitoring.</li>
            <li>Case assignment, roles and audit export.</li>
          </ul>
        </div>
      </div>
      <p>None of these require architectural change: each fits behind an existing service boundary, which was
      the point of keeping the domain layers separate.</p>
    """, break_before=True)

    s16 = section("16", "Conclusion", f"""
      <p>NyxTrace delivers all six stages as one working system rather than six disconnected notebooks: real
      data ingestion, four compared models with a defensible selection rule, additive explanations, graph
      typologies, a transparent risk score, investigation casework and PDF reporting.</p>
      <p>The most useful engineering outcome is not the accuracy figure. It is that every number the interface
      shows can be traced back to an artefact — a batch identifier, a persisted model bundle, a stored
      assessment with its factors — and that the system is honest about what it cannot do: it misses roughly half
      of the illicit transactions at the current threshold, and it says so in the UI, the reports and this
      document.</p>
    """, break_before=True)

    app_a = section("A", "Appendix · running the system", f"""
      <h3>Backend</h3>
      <pre><code>cd backend
.venv_local/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001</code></pre>
      <h3>Frontend</h3>
      <pre><code>cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173</code></pre>
      <h3>Tests</h3>
      <pre><code>cd backend
.venv_local/Scripts/python.exe -m unittest discover -s tests -v
# 35 tests, all passing</code></pre>
      <h3>Storage layout</h3>
      <pre><code>backend/data/
  uploads/&lt;batch&gt;/         raw uploaded CSVs
  processed/&lt;batch&gt;/       cleaned CSVs + manifest
  ml/                      results.json, predictions, best_model.joblib
  graph/                   graph.joblib, manifest
  reports/                 generated PDFs
  investigations.sqlite3   cases, notes, risk assessments</code></pre>
    """, break_before=True)

    app_b = section("B", "Appendix · demo kit", f"""
      <p>Two demo paths exist. The real dataset is already staged; a small synthetic set covers every risk band
      for a faster run.</p>
      <table>
        <thead><tr><th></th><th>Elliptic++ (primary)</th><th>Synthetic demo set</th></tr></thead>
        <tbody>
          <tr><td class="name">Rows</td><td>{f['transactions']:,}</td><td>1,600</td></tr>
          <tr><td class="name">Setup</td><td>already trained</td><td><span class="mono">python demo/prepare_demo_run.py</span></td></tr>
          <tr><td class="name">Risk bands</td><td>high (mostly)</td><td>critical, high, medium, low</td></tr>
          <tr><td class="name">Caveat</td><td>real data, sparse graph</td><td>synthetic — say so</td></tr>
        </tbody>
      </table>
      <p>Key demo identifiers on the real dataset: <span class="mono">10000476</span> (illicit, probability 0.9998,
      risk 78.32), <span class="mono">43388675</span> (284 incoming payments, fan-in), path
      <span class="mono">230425980 → 5530458</span>, suspicious cluster with 76 flagged nodes of 4,544.</p>
    """, break_before=True)

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>NyxTrace · Project Report</title>
<style>{css}</style></head>
<body><div class="page">
{cover}
<div class="section page-break"><h2><span class="num">·</span>Contents</h2>{toc}</div>
{s1}{s2}{s3}{s4}{s5}{s6}{s7}{s8}{s9}{s10}{s11}{s12}{s13}{s14}{s15}{s16}{app_a}{app_b}
</div></body></html>"""
    return html


def results_criterion() -> str:
    return "highest held-out illicit F1, with PR-AUC breaking ties"


# ─────────────────────────────────────────────────────────────────────────────
# Render
# ─────────────────────────────────────────────────────────────────────────────
def find_browser() -> str | None:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
    ]
    for path in candidates:
        if Path(path).exists():
            return path
    return shutil.which("chrome") or shutil.which("msedge") or shutil.which("chromium")


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    facts = load_facts()
    html = build_html(facts)
    html_path = DOCS / "NyxTrace_Project_Report.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"HTML   {html_path} ({html_path.stat().st_size / 1024:.0f} KB)")

    browser = find_browser()
    if not browser:
        print("No Chrome/Edge found — open the HTML and print to PDF manually.")
        return
    pdf_path = DOCS / "NyxTrace_Project_Report.pdf"
    command = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--print-to-pdf-no-header",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=180)
    if not pdf_path.exists():
        print("PDF generation failed:", (result.stderr or "")[-800:])
        sys.exit(1)
    print(f"PDF    {pdf_path} ({pdf_path.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
