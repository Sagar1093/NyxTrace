import React from 'react';
import { Activity, AlertTriangle } from 'lucide-react';
import { SectionHeader } from '@/components/ui';

const TECH_STACK = [
  {
    category: 'Frontend',
    color: '#397B68',
    items: ['React 18 + TypeScript', 'Vite 6', 'Tailwind CSS 3', 'React Router 6', 'React Flow', 'Recharts'],
  },
  {
    category: 'Backend',
    color: '#397B68',
    items: ['Python 3.11+', 'FastAPI 0.115', 'Pydantic v2', 'Uvicorn', 'Pandas 2.2', 'NumPy 1.26'],
  },
  {
    category: 'Machine Learning',
    color: '#A87A22',
    items: ['Scikit-learn 1.5', 'Logistic Regression', 'Random Forest', 'XGBoost', 'Soft-voting ensemble', 'SHAP (TreeSHAP, permutation)', 'Feature-ablation fallback', 'NetworkX 3.4'],
  },
  {
    category: 'Deployment',
    color: '#5E8F7C',
    items: ['Vercel — Frontend', 'Render — Backend', 'GitHub — Version Control'],
  },
];

const CAPABILITIES = [
  { label: 'ML-Based Detection',      desc: 'Logistic Regression, Random Forest, XGBoost and a soft-voting ensemble for suspicious-activity classification.', stage: 3 },
  { label: 'Graph Analytics',         desc: 'NetworkX-powered transaction network construction and community detection.', stage: 4 },
  { label: 'Money-Flow Route Tracing',desc: 'Shortest-path and upstream/downstream transaction relationship tracing.', stage: 4 },
  { label: 'Graph Pattern Detection',  desc: 'Fan-in, fan-out, bounded cycles, and suspicious-cluster indicators.',       stage: 4 },
  { label: 'Risk Scoring',            desc: 'Transparent investigation-risk scoring with ML and graph evidence.',        stage: 5 },
  { label: 'Investigation Reports',   desc: 'Downloadable investigation summaries and compliance-preparation exports.',  stage: 6 },
];

const ROADMAP = [
  { stage: 1, label: 'Project Foundation',         desc: 'Architecture, design system, navigation, frontend-backend connectivity.' },
  { stage: 2, label: 'Dataset Processing',         desc: 'CSV upload, validation, cleaning, feature preprocessing, dataset statistics.' },
  { stage: 3, label: 'Machine Learning',           desc: 'Model training, evaluation, predictions, and SHAP explanations.' },
  { stage: 4, label: 'Graph Intelligence',         desc: 'NetworkX graph, route tracing, pattern detection, React Flow visualisation.' },
  { stage: 5, label: 'Risk and Investigation',     desc: 'Investigation risk scoring, case management, notes, and activity history.' },
  { stage: 6, label: 'Investigation Reports',      desc: 'PDF report generation, persistence, downloads, and evidence exports.' },
];

export const About: React.FC = () => (
  <div className="max-w-4xl space-y-6">
    <SectionHeader
      title="About NyxTrace"
      subtitle="ML-Powered Money Laundering Detection & Intelligence Platform"
    />

    {/* Hero */}
    <div className="card p-8">
      <div className="flex items-start gap-5">
        <div className="flex h-14 w-14 flex-shrink-0 items-center justify-center rounded-2xl bg-brand">
          <Activity className="w-7 h-7 text-white" />
        </div>
        <div>
          <h2 className="text-xl font-semibold text-ink">NyxTrace</h2>
          <p className="text-muted mt-2 leading-relaxed text-sm">
            NyxTrace is an intelligent financial investigation platform designed to identify potentially
            suspicious financial activities and map how funds move through interconnected transaction networks.
            Built as a professional portfolio project, it demonstrates applied Data Science, Machine Learning,
            Graph Analytics, and Full-Stack Engineering in a FinTech context, targeting Anti-Money Laundering
            (AML) analysts, financial crime investigators, and banking compliance teams.
          </p>
        </div>
      </div>
    </div>

    {/* Disclaimer */}
    <div
      className="card p-5"
      style={{ border: '1px solid rgba(168,122,34,0.2)', backgroundColor: 'rgba(168,122,34,0.03)' }}
    >
      <div className="flex items-start gap-3">
        <AlertTriangle className="w-4 h-4 text-warn mt-0.5 flex-shrink-0" />
        <div>
          <p className="text-sm font-semibold text-warn mb-2">Important Disclaimer</p>
          <div className="text-xs text-muted leading-relaxed space-y-1.5">
            <p>NyxTrace is a research and portfolio project. It does not constitute licensed financial or legal advice.</p>
            <p>
              Machine learning model outputs indicate{' '}
              <strong className="text-body">statistical suspicion only</strong> and must not be used as
              sole evidence of criminal activity.
            </p>
            <p>All flagged accounts and transactions require qualified human review and formal investigative procedures before any action is taken.</p>
            <p>Dataset labels (licit / illicit / unknown) reflect dataset annotations — not confirmed legal determinations.</p>
          </div>
        </div>
      </div>
    </div>

    {/* Core capabilities */}
    <div className="card p-5">
      <p className="section-label mb-4">Core Capabilities</p>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {CAPABILITIES.map(({ label, desc, stage }) => (
          <div
            key={label}
            className="p-4 rounded-lg"
            style={{ backgroundColor: '#F0F4F2' }}
          >
            <div className="flex items-start justify-between gap-2">
              <p className="text-sm font-medium text-ink">{label}</p>
              <span
                className="font-mono flex-shrink-0"
                style={{
                  fontSize: '0.6rem',
                  padding: '1px 5px',
                  borderRadius: '3px',
                  backgroundColor: '#E4EBE7',
                  color: '#68756F',
                }}
              >
                S{stage}
              </span>
            </div>
            <p className="text-xs text-muted mt-1 leading-relaxed">{desc}</p>
          </div>
        ))}
      </div>
    </div>

    {/* Technology stack */}
    <div className="card p-5">
      <p className="section-label mb-4">Technology Stack</p>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {TECH_STACK.map(({ category, color, items }) => (
          <div key={category}>
            <p className="text-xs font-semibold mb-2" style={{ color }}>{category}</p>
            <ul className="space-y-1.5">
              {items.map(item => (
                <li key={item} className="flex items-center gap-2 text-xs text-muted">
                  <span className="w-1 h-1 rounded-full flex-shrink-0" style={{ backgroundColor: '#A9B4AE' }} />
                  {item}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </div>

    {/* Primary dataset */}
    <div className="card p-5">
      <p className="section-label mb-3">Primary Dataset — Elliptic++</p>
      <div className="text-xs text-muted leading-relaxed space-y-2">
        <p>
          The primary dataset is <strong className="text-body">Elliptic++</strong>, a Bitcoin
          transaction graph dataset containing labeled transaction nodes with features, class labels, and an
          edgelist representing transaction relationships.
        </p>
        <p>
          Dataset files:{' '}
          {['txs_features.csv', 'txs_classes.csv', 'txs_edgelist.csv'].map(f => (
            <code
              key={f}
              className="text-brand mx-0.5"
              style={{ backgroundColor: '#F0F4F2', padding: '1px 5px', borderRadius: '3px' }}
            >
              {f}
            </code>
          ))}
        </p>
        <p>
          Labels: <code style={{ backgroundColor: '#F0F4F2', padding: '1px 5px', borderRadius: '3px', color: '#A94B44' }}>1</code> illicit ·{' '}
          <code style={{ backgroundColor: '#F0F4F2', padding: '1px 5px', borderRadius: '3px', color: '#397B68' }}>2</code> licit ·{' '}
          <code style={{ backgroundColor: '#F0F4F2', padding: '1px 5px', borderRadius: '3px', color: '#68756F' }}>unknown</code>
        </p>
        <p className="text-muted italic">
          Note: Elliptic++ contains cryptocurrency data, not conventional bank records. Column schemas are
          inspected at preprocessing time — no hardcoded assumptions are made.
        </p>
      </div>
    </div>

    {/* Roadmap */}
    <div className="card p-5">
      <p className="section-label mb-4">Development Roadmap</p>
      <div className="space-y-2">
        {ROADMAP.map(({ stage, label, desc }) => (
          <div
            key={stage}
            className="flex items-start gap-4 p-3 rounded-lg"
            style={{ backgroundColor: '#F0F4F2' }}
          >
            <div
              className="w-6 h-6 rounded flex items-center justify-center text-xs font-bold flex-shrink-0"
              style={{ backgroundColor: '#E8F1ED', color: '#2E6555' }}
            >
              {stage}
            </div>
            <div>
              <p className="text-sm font-medium text-body">
                {label}
                <span className="ml-2 font-mono" style={{ fontSize: '0.6rem', color: '#397B68' }}>
                  COMPLETE
                </span>
              </p>
              <p className="text-xs text-muted mt-0.5">{desc}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  </div>
);
