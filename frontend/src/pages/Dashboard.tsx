import React from 'react';
import {
  TrendingUp,
  AlertTriangle,
  Users,
  Activity,
  ArrowRight,
  Database,
  GitFork,
  ShieldAlert,
  Clock,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { StatCard, SectionHeader, EmptyState } from '@/components/ui';
import { MLDashboardOverview } from '@/components/MLDashboardOverview';
import { useApi } from '@/hooks/useApi';
import { api } from '@/services/api';
import { formatNumber } from '@/utils';
import type { GraphStatistics, GraphStatus, MLStatus, PlatformStats, RiskReadiness } from '@/types';

/* ── Workflow step ─────────────────────────────────────────────── */
interface WorkflowStepProps {
  number: number;
  label: string;
  description: string;
  status: 'complete' | 'active' | 'pending';
}

const WorkflowStep: React.FC<WorkflowStepProps> = ({ number, label, description, status }) => {
  const styles = {
    complete: { bg: 'rgba(57,123,104,0.1)', border: 'rgba(57,123,104,0.3)', color: '#397B68' },
    active:   { bg: 'rgba(57,123,104,0.1)', border: 'rgba(57,123,104,0.3)', color: '#397B68' },
    pending:  { bg: '#FFFFFF', border: '#E4EBE7', color: '#A9B4AE' },
  };
  const s = styles[status];

  return (
    <div className={`flex gap-4 items-start ${status === 'pending' ? 'opacity-40' : ''}`}>
      <div
        className="flex-shrink-0 w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold"
        style={{ backgroundColor: s.bg, border: `1px solid ${s.border}`, color: s.color }}
      >
        {number}
      </div>
      <div>
        <p className="text-sm font-medium text-ink">{label}</p>
        <p className="text-xs text-muted mt-0.5">{description}</p>
      </div>
    </div>
  );
};

/* ── Quick action card ──────────────────────────────────────────── */
interface QuickAction {
  label: string;
  description: string;
  icon: React.ElementType;
  path: string;
  iconColor: string;
  bg: string;
  border: string;
}

const QUICK_ACTIONS: QuickAction[] = [
  {
    label: 'Upload Dataset',
    description: 'Start transaction analysis',
    icon: Database,
    path: '/analysis',
    iconColor: '#397B68',
    bg: 'rgba(57,123,104,0.08)',
    border: 'rgba(57,123,104,0.2)',
  },
  {
    label: 'Money Flow',
    description: 'Trace transaction routes',
    icon: GitFork,
    path: '/money-flow',
    iconColor: '#5E8F7C',
    bg: 'rgba(94,143,124,0.08)',
    border: 'rgba(94,143,124,0.2)',
  },
  {
    label: 'Risk Intelligence',
    description: 'Review suspicious activity',
    icon: ShieldAlert,
    path: '/risk',
    iconColor: '#A87A22',
    bg: 'rgba(168,122,34,0.08)',
    border: 'rgba(168,122,34,0.2)',
  },
];


/* ── Page ───────────────────────────────────────────────────────── */
export const Dashboard: React.FC = () => {
  const { data: stats, loading, error } = useApi<PlatformStats>(
    () => api.analysis.getStats() as Promise<PlatformStats>,
  );
  const datasetLoaded = stats?.total_transactions_analyzed != null;
  const { data: graphStatusResponse } = useApi(
    () => api.graph.status(),
  );
  const { data: graphStatsResponse } = useApi(
    () => api.graph.statistics().catch(() => null),
  );
  const { data: mlStatusResponse } = useApi(
    () => api.ml.status(),
  );
  const { data: riskStatusResponse } = useApi(
    () => api.risk.readiness(),
  );
  const graphStatus = (graphStatusResponse as { data?: GraphStatus } | null)?.data ?? null;
  const graphStats = (graphStatsResponse as { data?: GraphStatistics } | null)?.data ?? null;
  const mlStatus = (mlStatusResponse as { data?: MLStatus } | null)?.data ?? null;
  const riskStatus = (riskStatusResponse as { data?: RiskReadiness } | null)?.data ?? null;

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Intelligence Dashboard"
        subtitle="Financial investigation platform overview"
      />

      {/* Platform notice */}
      <div className="flex items-start gap-3 rounded-xl border border-brand/15 bg-brand-tint px-5 py-4">
        <Activity className="mt-0.5 h-4 w-4 flex-shrink-0 text-brand" strokeWidth={1.75} />
        <div>
          <p className="text-[13.5px] font-medium text-brand-deep">Full investigation pipeline</p>
          <p className="mt-1 text-xs leading-relaxed text-muted">
              Upload the Elliptic++ feature and class CSVs in Transaction Analysis, then train and review held-out
              model results. Unknown transactions remain separate from licit labels; model flags require human review.
            </p>
        </div>
      </div>

      {/* API error notice */}
      {error && (
        <div className="rounded-xl border border-danger/20 bg-dangerSoft px-5 py-4">
          <p className="text-xs text-danger">
            Backend unreachable — ensure the FastAPI server is running on port 8001.
          </p>
        </div>
      )}

      {/* KPI row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Transactions Analyzed"
          value={loading ? '—' : formatNumber(stats?.total_transactions_analyzed)}
          subtext={stats?.total_transactions_analyzed != null ? 'From uploaded dataset' : 'Upload a dataset to begin'}
          icon={<TrendingUp className="w-4 h-4" />}
        />
        <StatCard
          label="Suspicious Detected"
          value={loading ? '—' : formatNumber(stats?.suspicious_transactions_detected)}
          subtext="Current model flags appear in the ML summary below"
          icon={<AlertTriangle className="w-4 h-4" />}
        />
        <StatCard
          label="Graph Nodes"
          value={graphStats ? formatNumber(graphStats.nodes) : '—'}
          subtext={graphStatus?.status === 'ready' ? 'Actual transaction graph nodes' : 'Build graph to populate'}
          icon={<GitFork className="w-4 h-4" />}
        />
        <StatCard
          label="Active Investigations"
          value={loading ? '—' : (stats?.active_investigations ?? 0)}
          subtext="Investigation tracking"
          icon={<Activity className="w-4 h-4" />}
        />
      </div>

      <MLDashboardOverview />

      {/* Main grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Investigation workflow */}
        <div className="card p-5 lg:col-span-2">
          <p className="section-label mb-5">Investigation Workflow</p>
          <div className="space-y-4">
            <WorkflowStep number={1} label="Dataset Upload"       description="Upload transaction CSV for processing"             status={datasetLoaded ? 'complete' : 'active'} />
            <div className="ml-3.5 h-3 w-px bg-line" />
            <WorkflowStep number={2} label="Data Preprocessing"  description="Validation, cleaning, and feature extraction"      status={datasetLoaded ? 'complete' : 'pending'} />
            <div className="ml-3.5 h-3 w-px bg-line" />
            <WorkflowStep number={3} label="ML Detection"        description="Train, evaluate, explain, and review predictions"    status={mlStatus?.status === 'completed' ? 'complete' : datasetLoaded ? 'active' : 'pending'} />
            <div className="ml-3.5 h-3 w-px bg-line" />
            <WorkflowStep number={4} label="Graph Intelligence"  description="Transaction network construction and analysis"     status={graphStatus?.status === 'ready' ? 'complete' : datasetLoaded ? 'active' : 'pending'} />
            <div className="ml-3.5 h-3 w-px bg-line" />
            <WorkflowStep number={5} label="Risk Analysis"       description="Risk scoring and pattern identification"           status={riskStatus?.compatible ? 'complete' : graphStatus?.status === 'ready' ? 'active' : 'pending'} />
            <div className="ml-3.5 h-3 w-px bg-line" />
            <WorkflowStep number={6} label="Investigation Report" description="Summary and downloadable report generation"       status={riskStatus?.compatible ? 'active' : 'pending'} />
          </div>
        </div>

        {/* Quick access */}
        <div className="card p-5">
          <p className="section-label mb-4">Quick Access</p>
          <div className="space-y-3">
            {QUICK_ACTIONS.map(({ label, description, icon: Icon, path, iconColor, bg, border }) => (
              <Link
                key={path}
                to={path}
                className="group flex items-center gap-3 rounded-lg border border-line bg-white p-3 transition-colors hover:border-sage hover:bg-brand-tint"
              >
                <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-brand-tint transition-colors group-hover:bg-brand-light">
                  <Icon className="h-4 w-4 text-brand" strokeWidth={1.75} />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-ink">{label}</p>
                  <p className="text-xs text-muted">{description}</p>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-muted flex-shrink-0" />
              </Link>
            ))}
          </div>

          <div className="mt-5 border-t border-line pt-4">
            <p className="section-label mb-3">Recent Activity</p>
            <EmptyState
              icon={<Clock className="w-6 h-6" />}
              title="No Activity Yet"
              description="Analysis history will appear here after your first dataset upload."
            />
          </div>
        </div>
      </div>

    </div>
  );
};
