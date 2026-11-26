# NyxTrace demo kit

Two ways to demo. Both use the real application pipeline — nothing is faked in the UI.

| | **Plan A — Elliptic++ (recommended)** | **Plan B — synthetic demo set** |
|---|---|---|
| Dataset | Real Elliptic++ (203,769 transactions) | 1,600 generated transactions |
| Credibility | Real research dataset | Must be labelled "synthetic demo data" |
| Setup | Already loaded and trained in this workspace | One command, ~2 min |
| Metrics shown | 97.5 % accuracy, 48.5 % recall, 0.638 F1 (XGBoost) | 90.6 % accuracy, 58.8 % recall, 0.656 F1 (Random Forest) |
| Risk bands populated | High only (+ 1 medium) | **Critical, high, medium, low** |
| Graph demo | Sparse neighbourhoods, short paths | Dense hub, rings, fan-in/out, cycles |

**Use Plan A** if the audience cares that the numbers are real. **Use Plan B** if you need every chart
to look full, or as the fallback when the live upload/training is too slow or the network is down.

---

## Plan A — demo on the real Elliptic++ data (already staged)

The workspace is already in this state: dataset `20261125-141726-0c89c4b7`, four models compared and
XGBoost selected, graph built (203,769 nodes / 234,355 edges), 1,125 risk assessments stored.

### 1. Dashboard (1 min)
- 203,769 transactions analysed, 13,762 flagged, graph node count, stage 3 metric tiles.
- Say: "Elliptic++ is 77 % unknown-labelled; unknown is never treated as licit, it is only excluded
  from training."

### 2. Transaction Analysis → Stage 3 panel (3 min)
- Point at: the four-model held-out comparison (logistic baseline, random forest, XGBoost,
  soft-voting ensemble) — XGBoost wins with F1 0.638 and ROC-AUC 0.946; confusion matrix
  (8,418 TN / 15 FP / 210 FN / 198 TP); gain-based global feature importance.
- In **Transaction predictions**, click the row **`10000476`** (100 % illicit, ground truth illicit).
  The SHAP card opens: explanation type **SHAP attributions**, baseline probability, and signed
  contributions per feature. This is objective 4 from the spec.
- Explain the low recall honestly: the split is chronological (train steps 1–41, test 42–49) and
  Elliptic has concept drift, so ~47 % recall at a 0.5 threshold is the realistic result.

### 3. Money Flow (2 min)
- Search **`43388675`** → it has 284 incoming edges; click **Trace upstream** to show the neighbourhood
  and the fan-in list below.
- Find path: source **`230425980`**, destination **`5530458`** → 1 hop, highlighted in the graph.
- Suspicious clusters: `cluster-2` (76 flagged of 4,544, highest probability 92.9 %).

### 4. Risk Intelligence (1.5 min)
- Show the scoring method card: ML 70 %, connectivity 10 %, suspicious neighbours 10 %, pattern 10 %,
  scale 0–100 with Low/Medium/High/Critical bands.
- Assess **`10000476`** in the individual assessment box → 78.32 / 100, category **high**, with the
  contributing factors listed.
- Note: on real data the model's top probability plus a sparse neighbourhood tops out around 78, so
  the distribution shows mostly `high`. If someone asks about `critical`, that needs a dense cluster —
  which is exactly what Plan B demonstrates.

### 5. Investigation Cases (1.5 min)
- New case → title "Suspicious transaction 10000476", priority high, primary transaction `10000476`.
- Add a transaction, add a note ("Escalated for analyst review"), show the activity history.

### 6. Reports (1.5 min)
- Report name "Elliptic++ investigation summary", type Transaction Summary → Generate PDF → Download.
- Show the metadata panel: dataset batch, model batch, graph batch all match.

### 7. Close (30 s)
- About page disclaimer: statistical suspicion, not evidence; human review required.

---

## Plan B — demo on the synthetic set

```bash
# 1. backend must be running on 127.0.0.1:8001
cd nyxtrace-src
backend/.venv_local/Scripts/python.exe demo/prepare_demo_run.py
```

The script uploads the three CSVs, trains both models, builds the graph, stores 110 risk assessments
across all four bands, and rewrites `demo/demo-dataset/demo-ids.txt` with the IDs to use.

Regenerate the data at any time (same seed = same IDs):

```bash
backend/.venv_local/Scripts/python.exe demo/generate_demo_dataset.py --seed 7
```

What you get (verified run, seed 7):

- 1,600 transactions · 2,554 edges · illicit 190 / licit 945 / unknown 465
- Random Forest: accuracy 0.906 · precision 0.741 · recall 0.588 · F1 0.656 · ROC-AUC 0.879
- Risk: 7 critical, 53 high, 31 medium, 20 low from the new run
- Cheat sheet IDs: hub `100433` (94.62 / 100 critical), `101057` (92.80), `100699` (92.42);
  path `100433 → 101057`

### Switching back to Elliptic++

The original Elliptic++ CSVs are still on disk. Upload them again through Transaction Analysis:

```
backend/data/uploads/20261125-141726-0c89c4b7/txs_features.csv
backend/data/uploads/20261125-141726-0c89c4b7/txs_classes.csv
backend/data/uploads/20261125-141726-0c89c4b7/txs_edgelist.csv
```

Then retrain (Stage 3) and rebuild the graph (Money Flow). Training takes about a minute on 203,769 rows.

---

## Pre-demo checklist

1. Start the backend: `cd nyxtrace-src/backend && .venv_local/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001`
2. Start the frontend: `cd nyxtrace-src/frontend && npm run dev -- --host 127.0.0.1` → http://127.0.0.1:5173
3. Open Dashboard, Transaction Analysis, Money Flow, Risk, Cases and Reports once so the data is warm.
4. Keep `demo/demo-dataset/demo-ids.txt` open in a second window if you use Plan B.
5. Say "synthetic demo data" out loud the first time you show Plan B numbers.

## Honest caveats to have ready

- Real data recall is 47 % at the 0.5 threshold because the split is chronological and Elliptic drifts
  over time; raising the threshold trades recall for precision.
- Risk score is a transparent weighted score, not a calibrated probability.
- `unknown` labels are excluded from training and never counted as licit.
- The synthetic set is generated data; its clean signal mix is chosen to make the risk bands visible,
  not to represent real-world performance.
