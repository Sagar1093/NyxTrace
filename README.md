# NyxTrace
## ML-Powered Money Laundering Detection & Intelligence

NyxTrace is an intelligent financial investigation platform designed to identify potentially suspicious financial activities and map how funds move across interconnected transaction networks.

> **Important Disclaimer**: NyxTrace is a research and portfolio project. ML model outputs represent statistical suspicion only and must not be used as the sole basis for any legal or regulatory decision. All flagged transactions require qualified human review.

---

## Project Status

| Stage | Name | Status |
|-------|------|--------|
| 1 | Project Foundation | ✅ Complete |
| 2 | Dataset Processing | ✅ Complete |
| 3 | Machine Learning | ✅ Complete |
| 4 | Graph Intelligence | ✅ Complete |
| 5 | Investigation Intelligence | ✅ Complete |
| 6 | Finalisation | ✅ Complete |

---

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React 18 + TypeScript, Vite, Tailwind CSS, React Router |
| Backend | Python 3.11+, FastAPI, Pydantic v2, Uvicorn |
| Data | Pandas, NumPy |
| ML | Scikit-learn (Logistic Regression, Random Forest, soft-voting ensemble), XGBoost |
| Explainability | SHAP (TreeSHAP, permutation), feature-ablation fallback |
| Graph | NetworkX |
| Visualisation | Recharts, React Flow |
| Deployment | Vercel (frontend), Render (backend) |

---

## Project Structure

```
NyxTrace/
├── frontend/                   # React + TypeScript frontend
│   ├── src/
│   │   ├── components/         # Reusable UI components
│   │   │   └── ui/             # Core UI primitives
│   │   ├── pages/              # Application pages (6 sections)
│   │   ├── layouts/            # Page layout components
│   │   ├── hooks/              # Custom React hooks
│   │   ├── services/           # API service layer
│   │   ├── types/              # TypeScript type definitions
│   │   └── utils/              # Utility functions
│   ├── public/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── tsconfig.json
│
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── api/                # API route handlers
│   │   │   ├── health.py       # Health check endpoint
│   │   │   ├── analysis.py     # Analysis stats & status
│   │   │   ├── ml.py           # Stage 3 training and inference API
│   │   │   └── reports.py      # Reports listing
│   │   ├── services/
│   │   │   └── ml_engine.py    # Chunked dataset training and predictions
│   │   ├── core/               # Configuration and logging
│   │   │   ├── config.py       # Pydantic settings
│   │   │   └── logging.py      # Structured logging
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   │   ├── common.py       # Shared response models
│   │   │   └── analysis.py     # Analysis-specific models
│   │   └── main.py             # FastAPI application entry point
│   ├── requirements.txt
│   ├── tests/
│   ├── .env.example
│   └── .env                    # (not committed)
│
├── README.md
└── .gitignore
```

---

## Getting Started

### Prerequisites

- **Node.js** 18+ and **pnpm** (or npm)
- **Python** 3.11+
- Git

---

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment (already pre-configured for local dev)
# Edit .env if you need to change ports or CORS origins

# Start the development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

The API will be available at:
- **API Base**: http://localhost:8001
- **Swagger Docs**: http://localhost:8001/api/docs
- **ReDoc**: http://localhost:8001/api/redoc

---

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
pnpm install
# or: npm install

# Start the development server
pnpm dev
# or: npm run dev
```

The frontend will be available at: **http://localhost:5173**

The Vite dev server proxies all `/api` requests to `http://localhost:8001`, so both services must be running simultaneously for full functionality. Set `NYXTRACE_API_TARGET` in `frontend/.env` to override the proxy target.

---

## API Endpoints

| Method | Endpoint | Description | Status |
|--------|----------|-------------|--------|
| GET | `/` | Root — service info | ✅ |
| GET | `/api/health` | Health check | ✅ |
| GET | `/api/analysis/stats` | Platform statistics | ✅ (stub) |
| GET | `/api/analysis/status` | Analysis pipeline status | ✅ (stub) |
| POST | `/api/analysis/upload` | Upload and preprocess dataset CSVs | ✅ Stage 2 |
| GET | `/api/analysis/dataset` | Latest processed dataset summary | ✅ Stage 2 |
| GET | `/api/ml/readiness` | Check feature/class dataset readiness | ✅ Stage 3 |
| GET | `/api/ml/status` | Model and training status | ✅ Stage 3 |
| GET | `/api/ml/progress` | Background training progress | ✅ Stage 3 |
| POST | `/api/ml/train` | Compare, evaluate, and persist ML models | ✅ Stage 3 |
| GET | `/api/ml/evaluation` | Held-out model metrics | ✅ Stage 3 |
| GET | `/api/ml/models` | Model comparison results | ✅ Stage 3 |
| GET | `/api/ml/summary` | Dataset and prediction distribution statistics | ✅ Stage 3 |
| GET | `/api/ml/predictions` | Paginated transaction predictions | ✅ Stage 3 |
| GET | `/api/ml/suspicious` | Paginated predictions above illicit threshold | ✅ Stage 3 |
| GET | `/api/ml/feature-importance` | Selected-model global feature importance | ✅ Stage 3 |
| GET | `/api/ml/transactions/{id}/explanation` | Local SHAP transaction explanation (ablation fallback) | ✅ Stage 3 |
| POST | `/api/graph/build` | Build the transaction graph from the edgelist | ✅ Stage 4 |
| GET | `/api/graph/statistics` | Transaction network statistics | ✅ Stage 4 |
| GET | `/api/graph/neighborhood/{id}` | Bounded upstream/downstream neighborhood | ✅ Stage 4 |
| GET | `/api/graph/path` | Shortest money-flow path between two transactions | ✅ Stage 4 |
| GET | `/api/risk/assessments` | Paginated investigation risk assessments | ✅ Stage 5 |
| POST | `/api/risk/assess/bulk` | Assess a batch of transactions | ✅ Stage 5 |
| GET | `/api/reports` | List investigation reports | ✅ Stage 6 |
| GET | `/api/reports/{id}/download` | Download a generated PDF report | ✅ Stage 6 |
| GET | `/api/docs` | Swagger UI | ✅ |

### Stage 3 Model Workflow

Open **Transaction Analysis**, upload the Elliptic++ feature and class CSVs, then select **Train & evaluate**. Training compares class-weighted Logistic Regression and Random Forest models, an XGBoost gradient-boosted model, and a soft-voting ensemble that averages the Random Forest and XGBoost probabilities. When a reliable time-step field is present, the holdout is chronological; otherwise a reproducible stratified split is used. Only licit and illicit labels are supervised targets; unknown labels are excluded from training/evaluation and retained as ground truth for transaction predictions.

Training runs in the background; the page polls its progress and displays held-out metrics, model comparison, confusion matrix, global feature importance, paginated/sortable predictions, and local SHAP explanations. The model is selected by held-out illicit-class F1, with PR-AUC as the tie-breaker. ROC-AUC and PR-AUC are unavailable when the held-out split contains only one class.

`GET /api/ml/transactions/{id}/explanation` returns additive SHAP attributions in illicit-probability space: TreeSHAP (interventional, probability output) for the random forest and permutation SHAP for the logistic pipeline, both evaluated against the training-median transaction, so attributions plus `base_value` reconstruct the predicted probability. The top 20 features by absolute attribution are returned with `shap_value`, `contribution`, `direction`, observed value, and training median; `explanation_type` is `shap` when attributions were produced. If SHAP cannot run in the deployed environment, the endpoint falls back to training-median feature ablation and sets `explanation_type` to `ablation`. Attributions are sensitivity estimates, not causal accounts. The selected model, preprocessing medians, feature order, model configurations, evaluation results, and batched predictions are stored under `backend/data/ml/` (ignored by Git); artifacts from a prior dataset are not served as current results.

Investigation risk combines the ML probability with graph evidence and is reported on a **0–100** scale (weights 0.70 ML, 0.10 connectivity, 0.10 suspicious neighbours, 0.10 graph pattern), with bands low 0–39.99, medium 40–69.99, high 70–89.99 and critical 90–100. Assessments are versioned (`nyxtrace-risk-v2`); rows produced by an earlier scoring version are treated as outdated instead of being shown on the new scale.

Uploads accept up to three CSV files, with a 750 MB individual-file limit and an 800 MB combined limit. Files are streamed to disk and preprocessed in chunks; the frontend reports bytes sent separately from backend validation/processing. The Vite proxy allows two-hour uploads and targets port 8001 by default.

Run the backend tests from `backend/` with `python -m unittest discover -s tests -p "test_*.py"` and build the frontend from `frontend/` with `npm run build`.

---

## Application Sections

| Section | Path | Description | Stage |
|---------|------|-------------|-------|
| Dashboard | `/` | Platform overview and investigation workflow | ✅ Stage 1 |
| Transaction Analysis | `/analysis` | Dataset upload, preprocessing, and model workflow | ✅ Stages 2–3 |
| Money Flow Intelligence | `/money-flow` | Transaction network analysis and route tracing | ✅ Stage 4 |
| Risk Intelligence | `/risk` | ML/graph investigation risk and analytics | ✅ Stage 5 |
| Investigation Cases | `/cases` | Persistent investigation cases, notes, and history | ✅ Stage 5 |
| Investigation Reports | `/reports` | PDF reports and compliance-preparation exports | ✅ Stage 6 |
| About NyxTrace | `/about` | Platform overview, tech stack, and roadmap | ✅ Stage 1 |

---

## Datasets

### Elliptic++ (Primary)
Bitcoin transaction graph dataset with labeled transaction nodes.
- `txs_features.csv` — Transaction feature vectors with transaction ID and time-step fields; predictors are detected from the CSV schema
- `txs_classes.csv` — Transaction labels: `1` (illicit), `2` (licit), `3` (unknown)
- `txs_edgelist.csv` — Transaction graph edges

### IBM AMLSim (Planned)
Synthetic banking-style AML transaction data for realistic banking scenarios.

> **Note**: Elliptic++ contains **cryptocurrency** transaction data, not conventional bank records.
> Column schemas are inspected at preprocessing time — no hardcoded assumptions are made.

---

## Development Notes

- **Never commit `.env` files** — only `.env.example` is tracked.
- **Dataset CSV files** are excluded from version control (see `.gitignore`) due to their size.
- Backend and frontend are independently deployable services.
- CORS is configured for local development; update `ALLOWED_ORIGINS` in `.env` for production.
- Set `VITE_API_BASE_URL` in the frontend deployment environment to the public backend URL.
- Render: use `render.yaml`; mount persistent storage at `/opt/render/project/src/backend/data` for datasets, models, SQLite databases, graph artifacts, and reports.
- Vercel: deploy the `frontend/` directory and set `VITE_API_BASE_URL` to the public Render backend URL.
- Local development continues to use the Vite proxy on port 8001.
- Do not commit or push without explicit instruction.

---

## License

This project is developed for research and portfolio purposes.  
© 2024 All rights reserved.
