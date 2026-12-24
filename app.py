"""Fraudwatch: landing page and dashboard. Run with: python app.py"""
import numpy as np
import pandas as pd
from flask import Flask, redirect, render_template_string, request, url_for

from data import FEATURES
from model import FraudModel, analyse, metrics

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
model = FraudModel()
current = {"df": None}
G, P, W, GREY = "#2ee59d", "#ff4d9d", "#ffffff", "#777777"

HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Fraudwatch</title>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;600&family=Unbounded:wght@500;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}body{margin:0;background:#000;color:#fff;font:16px/1.6 Figtree,system-ui,sans-serif}
main{max-width:1100px;margin:auto;padding:28px 20px 64px}
h1,h2,h3,.brand,.big{font-family:Unbounded,system-ui,sans-serif;line-height:1.25}
h1{font-size:clamp(2rem,5vw,3.6rem);max-width:17ch;margin:64px 0 16px}h3{font-size:.95rem;margin:0}
a{color:#2ee59d}.brand{color:#2ee59d;text-decoration:none}
button,.btn{display:inline-block;font:600 1rem Figtree,sans-serif;background:#2ee59d;color:#000;border:0;border-radius:99px;padding:11px 24px;cursor:pointer;text-decoration:none}
:focus-visible{outline:3px solid #ff4d9d;outline-offset:3px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:20px;margin-top:32px}
.card{border:1px solid #333;border-radius:18px;padding:16px;min-width:0}
.empty{height:260px;display:grid;place-content:center;color:#888}.chart{height:300px}
.big{font-size:2.2rem;color:#2ee59d}.panel{background:#fff;color:#000;border-radius:24px;padding:24px;margin-top:32px}
.dots{display:flex;flex-wrap:wrap;gap:7px;margin:48px 0}.dots i{width:7px;height:7px;border-radius:50%;background:#333}
.dots .x{background:#ff4d9d;box-shadow:0 0 12px #ff4d9d}
input[type=range]{width:100%;accent-color:#ff4d9d}
.wrap{overflow-x:auto}table{width:100%;text-align:right;border-collapse:collapse}td,th{padding:7px;border-bottom:1px solid #333}
.error{color:#ff4d9d}
</style></head><body><main><a class="brand" href="/">Fraudwatch</a>"""

LANDING = HEAD + """
<h1>The fraud that matters hides in less than one percent.</h1>
<p>Fraudwatch looks past flattering accuracy scores and shows what you catch, what you miss and who gets a false alarm.</p>
<a class="btn" href="/dashboard">Open the dashboard</a>
<div class="dots" aria-hidden="true">{% for i in range(600) %}<i class="{{ 'x' if i in [47,233,391,528] else '' }}"></i>{% endfor %}</div>
<div class="grid">
<div><h3>Bring your own data</h3><p>Upload a CSV and get each transaction scored.</p></div>
<div><h3>See the whole picture</h3><p>Thirteen chart views, from score spread to a location map.</p></div>
<div><h3>Read it in plain words</h3><p>Results, discussion and projections that change with your data.</p></div>
</div></main></body></html>"""

DASH = HEAD + """
<div class="panel"><form method="post" action="/upload" enctype="multipart/form-data">
<b>Import transactions</b><br><input type="file" name="file" accept=".csv" required> <button>Analyse CSV</button></form>
{% if error %}<p><b>{{ error }}</b></p>{% endif %}
{% if m is not none or charts %}<form action="/dashboard"><label>Flag at a fraud score of <output id="o">{{ t }}</output> or higher
<input name="t" type="range" min="0.01" max="0.99" step="0.01" value="{{ t }}" oninput="o.value=this.value" onchange="this.form.submit()"></label></form>
<form method="post" action="/reset"><button>Clear data</button></form>{% endif %}</div>

<div class="grid">{% for name,key in [('Precision','precision'),('Recall','recall'),('F1 score','f1'),('Accuracy','accuracy')] %}
<div class="card"><h3>{{ name }}</h3><div class="big">{{ '%.1f%%'|format(m[key]*100) if m else '—' }}</div>
{% if not charts %}Enter data first{% elif not m %}Needs is_fraud{% endif %}</div>{% endfor %}</div>

<div class="panel"><h2>Analysis</h2>{% for title in ['Results','Discussion','Predictions'] %}
<h3>{{ title }}</h3><p>{{ report[title] if report else 'Enter data first.' }}</p>{% endfor %}</div>

<div class="grid">{% for title in titles %}<div class="card"><h3>{{ title }}</h3>
{% if not charts %}<div class="empty">Enter data first</div>
{% elif charts[loop.index0] %}<div class="chart" id="c{{ loop.index0 }}"></div>
{% else %}<div class="empty">Needs {{ 'lat and lon columns' if title.startswith('Map') else 'is_fraud column' }}</div>{% endif %}</div>{% endfor %}</div>

{% if rows %}<h2>Highest-risk flagged transactions</h2><div class="wrap"><table>
<tr><th>Score</th>{% for c in features %}<th>{{ c.replace('_',' ') }}</th>{% endfor %}</tr>
{% for r in rows %}<tr><td>{{ '%.2f'|format(r.score) }}</td>{% for c in features %}<td>{{ '%g'|format(r[c]) }}</td>{% endfor %}</tr>{% endfor %}</table></div>{% endif %}
</main>
{% if charts %}<script src="https://cdn.jsdelivr.net/npm/plotly.js-dist-min@2.35.2/plotly.min.js"></script>
<script>
{{ charts|tojson }}.forEach((c,i)=>{ if(!c) return;
 const axis={gridcolor:'#333',automargin:true};
 Plotly.newPlot('c'+i,c.data,Object.assign({paper_bgcolor:'#000',plot_bgcolor:'#000',font:{color:'#fff'},
 margin:{l:40,r:20,t:10,b:30},colorway:['#2ee59d','#ff4d9d','#ffffff','#777777'],legend:{orientation:'h'},
 xaxis:{...axis},yaxis:{...axis}},c.layout),{responsive:true,displayModeBar:false});});
</script>{% endif %}</body></html>"""

TITLES = ["Bar: outcomes", "Line: precision and recall by threshold", "Pie: flagged share",
          "Scatter: amount and distance", "Histogram: fraud scores", "Box and whisker: amounts",
          "Heatmap: correlations", "Area: transactions by hour", "Waterfall: fraud to alerts",
          "Funnel: screening", "Radar: average profile", "Treemap: flagged and cleared money",
          "Map: flagged locations"]


def chart(*traces, **layout):
    return {"data": list(traces), "layout": layout}


def build_charts(df, hit, m):
    groups = [("Cleared", df[~hit], G), ("Flagged", df[hit], P)]
    sample = [(n, g if n == "Flagged" else g.sample(min(len(g), 1500), random_state=1), c) for n, g, c in groups]
    cuts = [i / 20 for i in range(1, 20)]
    bar = line = water = None
    if m:
        names = ["Caught", "Missed", "False alarm", "Cleared"]
        counts = [m[k] for k in ("tp", "fn", "fp", "tn")]
        bar = chart({"type": "bar", "x": names, "y": counts, "text": counts,
                     "marker": {"color": [G, P, W, GREY]}}, yaxis={"type": "log"})
        curve = [metrics(df.is_fraud, df.score >= c) for c in cuts]
        line = chart(*[{"x": cuts, "y": [r[k] for r in curve], "name": k} for k in ("precision", "recall")])
        water = chart({"type": "waterfall", "x": ["All fraud", "Missed", "False alarms", "Alerts"],
                       "measure": ["absolute", "relative", "relative", "total"],
                       "y": [m["tp"] + m["fn"], -m["fn"], m["fp"], 0],
                       "increasing": {"marker": {"color": W}}, "decreasing": {"marker": {"color": P}},
                       "totals": {"marker": {"color": G}}})
    hours = df.hour.value_counts().reindex(range(24), fill_value=0)
    corr = df[FEATURES + ["score"]].corr().fillna(0).round(2)
    top = df[FEATURES].max().replace(0, 1)
    axes = [f.replace("_", " ") for f in FEATURES]
    stages = [len(df), int((df.score >= min(0.1, hit_cut(df, hit))).sum()), int(hit.sum())]
    stage_names = ["All", "Some suspicion", "Flagged"]
    if m:
        stages.append(m["tp"])
        stage_names.append("Confirmed fraud")
    geo = None
    if {"lat", "lon"} <= set(df):
        places = df[hit].groupby(["lat", "lon"]).size()
        geo = chart({"type": "scattergeo", "lat": [k[0] for k in places.index], "lon": [k[1] for k in places.index],
                     "text": [f"{n} flagged" for n in places], "marker": {"color": P, "size": (8 + np.sqrt(places) * 3).tolist()}},
                    geo={"bgcolor": "#000", "showland": True, "landcolor": "#222"})
    return [
        bar, line,
        chart({"type": "pie", "labels": ["Cleared", "Flagged"], "values": [int((~hit).sum()), int(hit.sum())],
               "sort": False, "marker": {"colors": [G, P]}}),
        chart(*[{"type": "scatter", "mode": "markers", "name": n, "x": g.amount.tolist(),
                 "y": g.distance_km.tolist(), "marker": {"color": c}} for n, g, c in sample],
              xaxis={"title": "Amount", "type": "log"}, yaxis={"title": "Distance (km)"}),
        chart({"type": "histogram", "x": df.score.round(3).tolist(), "nbinsx": 20}, yaxis={"type": "log"}),
        chart(*[{"type": "box", "name": n, "y": g.amount.tolist(), "marker": {"color": c}} for n, g, c in groups],
              yaxis={"type": "log"}),
        chart({"type": "heatmap", "z": corr.values.tolist(), "x": list(corr), "y": list(corr),
               "zmin": -1, "zmax": 1, "colorscale": [[0, G], [.5, "#000000"], [1, P]]}),
        chart({"x": list(range(24)), "y": hours.tolist(), "fill": "tozeroy"}),
        water,
        chart({"type": "funnel", "y": stage_names, "x": stages}, margin={"l": 110, "r": 10, "t": 10, "b": 20}),
        chart(*[{"type": "scatterpolar", "fill": "toself", "name": n, "theta": axes, "line": {"color": c},
                 "r": (g[FEATURES].mean() / top).fillna(0).tolist()} for n, g, c in groups],
              polar={"bgcolor": "#000", "radialaxis": {"showticklabels": False}}, margin={"l": 70, "r": 70, "t": 30, "b": 30}),
        chart({"type": "treemap", "labels": ["Cleared", "Flagged"], "parents": ["", ""],
               "values": [float(g.amount.sum()) for _, g, _ in groups], "textinfo": "label+value",
               "marker": {"colors": [G, P]}}),
        geo]


def hit_cut(df, hit):
    """Lowest flagged score, so the funnel never widens at low thresholds."""
    return df.score[hit].min() if hit.any() else 0.1


def read_csv(file):
    df = pd.read_csv(file)
    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    df = df[FEATURES + [c for c in ("is_fraud", "lat", "lon") if c in df]].apply(pd.to_numeric)
    if df.empty or len(df) > 20000 or df.isna().any().any():
        raise ValueError("Use 1 to 20,000 rows with no blank cells.")
    if "is_fraud" in df and not df.is_fraud.isin([0, 1]).all():
        raise ValueError("is_fraud must contain only 0 or 1.")
    return df


@app.get("/")
def landing():
    return render_template_string(LANDING)


@app.get("/dashboard")
def dashboard(error=None):
    t = min(max(request.args.get("t", model.threshold, type=float), 0.01), 0.99)
    m = report = charts = None
    rows = []
    if current["df"] is not None:
        df = current["df"].assign(score=model.score(current["df"]))
        hit = df.score >= t
        m = metrics(df.is_fraud, hit) if "is_fraud" in df else None
        report, charts = analyse(df, hit, m), build_charts(df, hit, m)
        rows = df[hit].nlargest(15, "score").to_dict("records")
    return render_template_string(DASH, t=t, m=m, report=report, charts=charts, rows=rows,
                                  titles=TITLES, features=FEATURES, error=error)


@app.post("/upload")
def upload():
    try:
        current["df"] = read_csv(request.files["file"])
    except (ValueError, KeyError) as problem:
        return dashboard(error=f"Couldn’t read that file. {problem}"), 400
    return redirect(url_for("dashboard"))


@app.post("/reset")
def reset():
    current["df"] = None
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(port=5001)
