import React, { useCallback, useEffect, useState } from 'react';
import {
  AlertCircle,
  BrainCircuit,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Loader2,
  Search,
  ShieldAlert,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { APIError, api } from '@/services/api';
import type {
  APIResponse,
  MLEvaluation,
  MLExplanation,
  MLReadiness,
  MLStatus,
  PaginatedPredictions,
} from '@/types';

const number = (value: number | undefined) => (value ?? 0).toLocaleString();
const percent = (value: number | null | undefined) =>
  typeof value === 'number' && Number.isFinite(value) ? `${(value * 100).toFixed(1)}%` : '—';

export const MLIntelligencePanel: React.FC = () => {
  const [readiness, setReadiness] = useState<MLReadiness | null>(null);
  const [status, setStatus] = useState<MLStatus | null>(null);
  const [evaluation, setEvaluation] = useState<MLEvaluation | null>(null);
  const [predictions, setPredictions] = useState<PaginatedPredictions | null>(null);
  const [explanation, setExplanation] = useState<MLExplanation | null>(null);
  const [threshold, setThreshold] = useState(0.5);
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [suspiciousOnly, setSuspiciousOnly] = useState(true);
  const [sortBy, setSortBy] = useState<'transaction_id' | 'predicted_class' | 'illicit_probability' | 'confidence'>('illicit_probability');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [loading, setLoading] = useState(true);
  const [predictionsLoading, setPredictionsLoading] = useState(false);
  const [training, setTraining] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadEvaluation = useCallback(async () => {
    try {
      const response = await api.ml.evaluation();
      setEvaluation(response.data ?? null);
    } catch (err) {
      if (err instanceof APIError && err.status === 409) {
        setEvaluation(null);
      } else if (err instanceof Error) {
        setError(err.message);
      }
    }
  }, []);

  const loadPredictions = useCallback(async () => {
    setPredictionsLoading(true);
    try {
      const response = await api.ml.predictions({
        page,
        pageSize: 10,
        threshold,
        search,
        suspiciousOnly,
        sortBy,
        sortOrder,
      });
      setPredictions(response.data ?? null);
    } catch (err) {
      if (err instanceof APIError && err.status === 409) {
        setPredictions(null);
      } else if (err instanceof Error) {
        setError(err.message);
      }
    } finally {
      setPredictionsLoading(false);
    }
  }, [page, search, sortBy, sortOrder, suspiciousOnly, threshold]);

  const loadState = useCallback(async () => {
    try {
      const [readyResponse, statusResponse] = await Promise.all([
        api.ml.readiness(),
        api.ml.status(),
      ]);
      setReadiness(readyResponse.data ?? null);
      setStatus(statusResponse.data ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load ML service status.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadState();
  }, [loadState]);

  useEffect(() => {
    const refreshDatasetState = () => {
      setEvaluation(null);
      setPredictions(null);
      setExplanation(null);
      void loadState();
    };
    window.addEventListener('nyxtrace:dataset-updated', refreshDatasetState);
    return () => window.removeEventListener('nyxtrace:dataset-updated', refreshDatasetState);
  }, [loadState]);

  useEffect(() => {
    if (status?.status !== 'running') return undefined;
    const timer = window.setInterval(() => {
      void loadState();
    }, 2000);
    return () => window.clearInterval(timer);
  }, [loadState, status?.status]);

  useEffect(() => {
    if (status?.status === 'completed') {
      void loadEvaluation();
      void loadPredictions();
    }
  }, [loadEvaluation, loadPredictions, status?.status]);

  useEffect(() => {
    setPage(1);
  }, [search, sortBy, sortOrder, threshold, suspiciousOnly]);

  const changeSort = (
    field: 'transaction_id' | 'predicted_class' | 'illicit_probability' | 'confidence',
  ) => {
    if (sortBy === field) {
      setSortOrder(current => current === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setSortOrder(field === 'transaction_id' || field === 'predicted_class' ? 'asc' : 'desc');
    }
    setPage(1);
  };

  const startTraining = async () => {
    setError(null);
    setTraining(true);
    try {
      const response = await api.ml.train(threshold);
      if (response.data) setStatus(response.data);
      setEvaluation(null);
      setPredictions(null);
      setExplanation(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not start training.');
    } finally {
      setTraining(false);
    }
  };

  const inspectTransaction = async (transactionId: string) => {
    setError(null);
    try {
      const response = await api.ml.explain(transactionId);
      setExplanation(response.data ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not load transaction explanation.');
    }
  };

  const chartData = evaluation
    ? Object.entries(evaluation.models).map(([model, metrics]) => ({
        model: model.replace('Soft Voting Ensemble', 'Ensemble'),
        Accuracy: metrics.accuracy,
        Precision: metrics.precision,
        Recall: metrics.recall,
        F1: metrics.f1,
        'ROC-AUC': metrics.roc_auc,
        'PR-AUC': metrics.pr_auc,
      }))
    : [];
  const matrix = evaluation?.metrics.confusion_matrix;

  return (
    <section className="space-y-5">
      <div className="card p-5 md:p-6">
        <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
          <div className="flex items-start gap-3">
            <div className="rounded-lg bg-brand-light p-2 text-brand-deep">
              <BrainCircuit className="w-5 h-5" />
            </div>
            <div>
              <p className="section-label">Machine Learning Intelligence</p>
              <p className="text-sm text-muted mt-1">
                Compare supervised models on labeled records. Unknown ground-truth transactions remain excluded from training.
              </p>
            </div>
          </div>
          <button
            type="button"
            className="btn-primary whitespace-nowrap disabled:opacity-40"
            onClick={startTraining}
            disabled={!readiness?.ready || status?.status === 'running' || training || loading}
          >
            {training || status?.status === 'running'
              ? <><Loader2 className="w-4 h-4 animate-spin" /> Training models</>
              : <><BrainCircuit className="w-4 h-4" /> Train &amp; evaluate</>}
          </button>
        </div>

        <div className="mt-5 grid grid-cols-2 md:grid-cols-4 gap-3">
          <SummaryCell label="Dataset status" value={loading ? 'Checking…' : readiness?.ready ? 'Ready' : 'Not ready'} tone={readiness?.ready ? 'green' : 'muted'} />
          <SummaryCell label="Feature rows" value={number(readiness?.total_transactions)} />
          <SummaryCell label="Licit / illicit" value={`${number(readiness?.label_counts.licit)} / ${number(readiness?.label_counts.illicit)}`} />
          <SummaryCell label="Unknown excluded" value={number(readiness?.label_counts.unknown)} />
        </div>
        {readiness && !readiness.ready && <p className="text-xs text-warn mt-3">{readiness.message}</p>}

        <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="min-w-0">
            <p className={`text-xs ${status?.status === 'stale' ? 'text-warn' : 'text-body'}`}>
              {status?.message ?? 'Ready to train Logistic Regression, Random Forest and XGBoost with a soft-voting ensemble.'}
            </p>
            {status?.error && <p className="text-xs text-danger mt-1">{status.error}</p>}
            {status?.best_model && <p className="text-xs text-brand mt-1">Selected: {status.best_model}</p>}
          </div>
          <label className="flex items-center gap-2 text-xs text-muted whitespace-nowrap">
            Illicit threshold
            <input
              type="number"
              min="0.05"
              max="0.95"
              step="0.05"
              value={threshold}
              onChange={event => setThreshold(Math.min(0.95, Math.max(0.05, Number(event.target.value))))}
              className="w-20 rounded-md border border-line bg-white px-2 py-1 text-xs text-ink"
            />
          </label>
        </div>
        {status?.status === 'running' && (
          <div className="mt-3">
            <div className="h-1.5 rounded-full bg-mist overflow-hidden">
              <div className="h-full bg-brand transition-all" style={{ width: `${status.progress}%` }} />
            </div>
            <p className="text-[0.65rem] text-muted mt-1">{status.progress}% · processing in the background</p>
          </div>
        )}
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-xl border border-danger/20 bg-dangerSoft px-4 py-3">
          <AlertCircle className="w-4 h-4 text-danger mt-0.5" />
          <p className="text-xs text-danger">{error}</p>
        </div>
      )}

      {!evaluation ? (
        <div className="card p-8 text-center">
          {status?.status === 'running' ? <Loader2 className="w-6 h-6 animate-spin text-brand mx-auto" /> : <BrainCircuit className="w-6 h-6 text-muted mx-auto" />}
          <p className="text-sm text-body mt-3">
            {status?.status === 'running'
              ? 'Training and evaluating models…'
              : status?.status === 'stale'
                ? 'Saved results are stale'
                : 'No completed model evaluation yet'}
          </p>
          <p className="text-xs text-muted mt-1">
            {status?.status === 'stale'
              ? 'The latest dataset differs from the dataset used by the saved model. Retrain to refresh results.'
              : 'Training outputs, metrics, and predictions will appear here.'}
          </p>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
            <MetricCard label="Illicit precision" value={percent(evaluation.metrics.precision)} />
            <MetricCard label="Illicit recall" value={percent(evaluation.metrics.recall)} />
            <MetricCard label="Illicit F1" value={percent(evaluation.metrics.f1)} />
            <MetricCard label="ROC-AUC" value={percent(evaluation.metrics.roc_auc)} />
            <MetricCard label="PR-AUC" value={percent(evaluation.metrics.pr_auc)} />
            <MetricCard label="Accuracy" value={percent(evaluation.metrics.accuracy)} />
          </div>

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
            <div className="card p-5">
              <p className="section-label">Held-out model comparison</p>
              <p className="text-xs text-muted mt-1">
                Best: {evaluation.best_model} · {evaluation.selection_criterion}
              </p>
              <div className="h-72 mt-4">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 8, right: 8, left: -18, bottom: 4 }}>
                    <CartesianGrid stroke="#E4EBE7" strokeDasharray="3 3" />
                    <XAxis dataKey="model" tick={{ fill: '#68756F', fontSize: 11 }} />
                    <YAxis domain={[0, 1]} tick={{ fill: '#68756F', fontSize: 10 }} />
                    <Tooltip contentStyle={{ background: '#F0F4F2', border: '1px solid #E4EBE7', borderRadius: 8, fontSize: 11 }} />
                    <Bar dataKey="Accuracy" fill="#68756F" />
                    <Bar dataKey="Precision" fill="#397B68" />
                    <Bar dataKey="Recall" fill="#5E8F7C" />
                    <Bar dataKey="F1" fill="#2E6555" />
                    <Bar dataKey="ROC-AUC" fill="#A7C4B5" />
                    <Bar dataKey="PR-AUC" fill="#A87A22" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <p className="text-xs text-muted mt-1">
                Chronological split: {evaluation.dataset.split_strategy.replace(/_/g, ' ')}
                {evaluation.dataset.time_column && ` at ${evaluation.dataset.time_column} ${evaluation.dataset.time_cutoff}`}.
              </p>
              {evaluation.metrics.unavailable_metric_reason && (
                <p className="text-xs text-warn mt-2">{evaluation.metrics.unavailable_metric_reason}</p>
              )}
            </div>

            <div className="card p-5 space-y-4">
              <p className="section-label">Selected model · {evaluation.best_model}</p>
              <div className="grid grid-cols-2 gap-3">
                <SummaryCell label="Available labeled records" value={number(evaluation.dataset.available_supervised_records)} />
                <SummaryCell label="Training records" value={number(evaluation.dataset.trained_records)} />
                <SummaryCell label="Evaluation records" value={number(evaluation.dataset.evaluated_records)} />
                <SummaryCell label="Sampling applied" value={evaluation.dataset.sampling_applied ? 'Yes' : 'No'} tone={evaluation.dataset.sampling_applied ? 'amber' : 'green'} />
                <SummaryCell label="Train licit / illicit" value={`${number(evaluation.dataset.trained_class_distribution.licit)} / ${number(evaluation.dataset.trained_class_distribution.illicit)}`} />
                <SummaryCell label="Test licit / illicit" value={`${number(evaluation.dataset.evaluated_class_distribution.licit)} / ${number(evaluation.dataset.evaluated_class_distribution.illicit)}`} />
              </div>
              {matrix && (
                <div>
                  <p className="text-xs font-medium text-body mb-2">Confusion matrix · positive class: illicit</p>
                  <div className="grid grid-cols-3 gap-px text-center text-xs overflow-hidden rounded-lg" style={{ backgroundColor: '#E4EBE7' }}>
                    {['Actual / Predicted', 'Licit', 'Illicit', 'Licit', number(matrix.true_negative), number(matrix.false_positive), 'Illicit', number(matrix.false_negative), number(matrix.true_positive)].map((value, index) => (
                      <div key={index} className={`p-2 ${index < 3 ? 'text-muted' : 'text-ink'}`} style={{ backgroundColor: '#F0F4F2' }}>{value}</div>
                    ))}
                  </div>
                  <p className="text-xs text-muted mt-2">
                    False positive rate {percent(evaluation.metrics.false_positive_rate)} · false negative rate {percent(evaluation.metrics.false_negative_rate)}
                  </p>
                </div>
              )}
              <p className="text-xs text-muted">
                Class imbalance is handled with class weighting. Unknown ground truth ({number(evaluation.dataset.unknown_records_excluded_from_supervision)} records) is never used as licit training data.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
            <div className="card p-5">
              <p className="section-label">Global feature importance</p>
              <p className="text-xs text-muted mt-1">{evaluation.global_feature_importance[0]?.method ?? 'Model-specific importance'}</p>
              <div className="h-80 mt-4">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={evaluation.global_feature_importance.slice(0, 12).reverse()} layout="vertical" margin={{ left: 18, right: 20 }}>
                    <CartesianGrid stroke="#E4EBE7" strokeDasharray="3 3" />
                    <XAxis type="number" tick={{ fill: '#68756F', fontSize: 10 }} />
                    <YAxis type="category" dataKey="feature" width={130} tick={{ fill: '#68756F', fontSize: 10 }} />
                    <Tooltip contentStyle={{ background: '#F0F4F2', border: '1px solid #E4EBE7', borderRadius: 8, fontSize: 11 }} />
                    <Bar dataKey="importance" fill="#397B68" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card p-5">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <p className="section-label">Transaction predictions</p>
                  <p className="text-xs text-muted mt-1">Predictions are model estimates, not evidence of wrongdoing.</p>
                </div>
                <label className="flex items-center gap-2 text-xs text-muted">
                  <input type="checkbox" checked={suspiciousOnly} onChange={event => setSuspiciousOnly(event.target.checked)} />
                  Above threshold only
                </label>
              </div>
              <div className="relative mt-4">
                <Search className="w-3.5 h-3.5 text-muted absolute left-3 top-2.5" />
                <input
                  type="search"
                  value={search}
                  onChange={event => setSearch(event.target.value)}
                  placeholder="Search transaction ID"
                  className="field py-2 pl-9"
                />
              </div>
              <div className="overflow-x-auto mt-3">
                <table className="data-table">
                  <thead>
                    <tr className="text-muted" style={{ borderBottom: '1px solid #E4EBE7' }}>
                      <SortableHeader label="Transaction ID" field="transaction_id" sortBy={sortBy} sortOrder={sortOrder} onSort={changeSort} align="left" />
                      <SortableHeader label="Prediction" field="predicted_class" sortBy={sortBy} sortOrder={sortOrder} onSort={changeSort} align="left" />
                      <SortableHeader label="Illicit probability" field="illicit_probability" sortBy={sortBy} sortOrder={sortOrder} onSort={changeSort} align="right" />
                      <SortableHeader label="Confidence" field="confidence" sortBy={sortBy} sortOrder={sortOrder} onSort={changeSort} align="right" />
                      <th className="text-left p-2">Model</th>
                      <th className="text-left p-2">Ground truth</th>
                    </tr>
                  </thead>
                  <tbody>
                    {predictions?.items.map(item => (
                      <tr
                        key={item.transaction_id}
                        onClick={() => void inspectTransaction(item.transaction_id)}
                        className="cursor-pointer hover:bg-mist/40"
                      >
                        <td className="p-2 text-body font-mono">{item.transaction_id}</td>
                        <td className={`p-2 capitalize ${item.predicted_class === 'illicit' ? 'text-warn' : 'text-brand'}`}>
                          {item.predicted_class === 'illicit' && <ShieldAlert className="w-3 h-3 inline mr-1" />}
                          {item.predicted_class}
                        </td>
                        <td className="p-2 text-right text-body">{percent(item.illicit_probability)}</td>
                        <td className="p-2 text-right text-body">{percent(item.confidence)}</td>
                        <td className="p-2 text-muted">{item.selected_model}</td>
                        <td className="p-2 capitalize text-muted">{item.ground_truth_label}</td>
                      </tr>
                    ))}
                    {!predictionsLoading && !predictions?.items.length && (
                      <tr><td colSpan={6} className="p-6 text-center text-muted">No predictions match these filters.</td></tr>
                    )}
                    {predictionsLoading && <tr><td colSpan={6} className="p-6 text-center text-muted">Loading predictions…</td></tr>}
                  </tbody>
                </table>
              </div>
              <div className="flex items-center justify-between mt-3">
                <p className="text-xs text-muted">{number(predictions?.total)} matching transactions</p>
                <div className="flex items-center gap-2">
                  <button className="rounded-md p-1 text-muted hover:bg-mist disabled:opacity-30" disabled={page <= 1} onClick={() => setPage(current => Math.max(1, current - 1))}><ChevronLeft className="w-4 h-4" /></button>
                  <span className="text-xs text-muted">{page} / {Math.max(1, predictions?.total_pages ?? 1)}</span>
                  <button className="rounded-md p-1 text-muted hover:bg-mist disabled:opacity-30" disabled={!predictions || page >= predictions.total_pages} onClick={() => setPage(current => current + 1)}><ChevronRight className="w-4 h-4" /></button>
                </div>
              </div>
            </div>
          </div>

          {explanation && (
            <div className="card p-5">
              <div className="flex items-start gap-3">
                <CheckCircle2 className="w-4 h-4 text-brand mt-0.5" />
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="section-label">Transaction explanation · {explanation.transaction_id}</p>
                    <span className={`rounded-full px-2 py-0.5 text-[10px] font-medium ${explanation.explanation_type === 'shap' ? 'bg-brand-light text-brand-deep' : 'bg-warnSoft text-warn'}`}>
                      {explanation.explanation_type === 'shap' ? 'SHAP attributions' : 'Ablation fallback'}
                    </span>
                  </div>
                  <p className="text-xs text-muted mt-1">
                    {explanation.predicted_class} · illicit probability {percent(explanation.illicit_probability)}
                    {typeof explanation.base_value === 'number' && ` · baseline ${percent(explanation.base_value)}`}
                    {' · original label '}{explanation.ground_truth_label}
                  </p>
                  <p className="text-xs text-muted mt-1">{explanation.method}</p>
                  <div className="mt-3 space-y-1.5">
                    {explanation.features.slice(0, 10).map(feature => (
                      <div key={feature.feature} className="grid grid-cols-[minmax(0,1fr)_auto_7rem] items-center gap-3 text-xs">
                        <span className="truncate text-body">{feature.feature}</span>
                        <span className="text-muted">value {feature.observed_value.toPrecision(4)}</span>
                        <div className="flex items-center justify-end gap-2">
                          <div className="h-1.5 w-12 rounded-full overflow-hidden" style={{ backgroundColor: '#E4EBE7' }}>
                            <div
                              className="h-full"
                              style={{
                                width: `${Math.max(4, (Math.abs(feature.contribution) / (Math.abs(explanation.features[0].contribution) || 1)) * 100)}%`,
                                backgroundColor: feature.contribution >= 0 ? '#A87A22' : '#397B68',
                              }}
                            />
                          </div>
                          <span className={`text-right ${feature.contribution >= 0 ? 'text-warn' : 'text-brand'}`}>
                            {feature.contribution >= 0 ? '+' : ''}{percent(feature.contribution)}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                  <p className="text-xs text-muted mt-3">
                    Signed probability-space attributions ranked across {explanation.total_feature_count} features;
                    amber raises illicit risk, green lowers it.
                  </p>
                </div>
              </div>
            </div>
          )}
        </>
      )}
    </section>
  );

  function SortableHeader({
    label,
    field,
    sortBy,
    sortOrder,
    onSort,
    align,
  }: {
    label: string;
    field: 'transaction_id' | 'predicted_class' | 'illicit_probability' | 'confidence';
    sortBy: 'transaction_id' | 'predicted_class' | 'illicit_probability' | 'confidence';
    sortOrder: 'asc' | 'desc';
    onSort: (field: 'transaction_id' | 'predicted_class' | 'illicit_probability' | 'confidence') => void;
    align: 'left' | 'right';
  }) {
    return (
      <th className={`p-2 ${align === 'right' ? 'text-right' : 'text-left'}`}>
        <button
          type="button"
          className="inline-flex items-center gap-1 hover:text-body"
          onClick={() => onSort(field)}
          aria-label={`Sort by ${label}`}
        >
          {label}
          {sortBy === field && <span aria-hidden="true">{sortOrder === 'asc' ? '↑' : '↓'}</span>}
        </button>
      </th>
    );
  }
};

const SummaryCell: React.FC<{ label: string; value: string; tone?: 'green' | 'amber' | 'muted' }> = ({ label, value, tone = 'muted' }) => (
  <div className="min-w-0 rounded-lg bg-mist p-3">
    <p className="text-[0.62rem] uppercase tracking-wider text-muted truncate">{label}</p>
    <p className={`text-sm font-semibold mt-1 truncate ${tone === 'green' ? 'text-brand' : tone === 'amber' ? 'text-warn' : 'text-ink'}`}>{value}</p>
  </div>
);

const MetricCard: React.FC<{ label: string; value: string }> = ({ label, value }) => (
  <div className="card p-4">
    <p className="text-[0.62rem] uppercase tracking-wider text-muted">{label}</p>
    <p className="text-xl font-semibold text-ink mt-2">{value}</p>
  </div>
);
