import React, { useEffect, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  BarChart3,
  GitFork,
  ShieldAlert,
  FileText,
  Info,
  PanelLeftClose,
  PanelLeftOpen,
  Activity,
  BriefcaseBusiness,
  Menu,
  X,
} from 'lucide-react';
import { cn } from '@/utils';
import { StatusBadge } from '@/components/ui';
import { api } from '@/services/api';
import type { GraphStatus, MLStatus, RiskReadiness } from '@/types';

const NAV_ITEMS = [
  { label: 'Dashboard',            path: '/',           icon: LayoutDashboard },
  { label: 'Transaction Analysis', path: '/analysis',   icon: BarChart3       },
  { label: 'Money Flow',           path: '/money-flow', icon: GitFork         },
  { label: 'Risk Intelligence',    path: '/risk',       icon: ShieldAlert     },
  { label: 'Investigation Cases',  path: '/cases',      icon: BriefcaseBusiness },
  { label: 'Reports',              path: '/reports',    icon: FileText        },
  { label: 'About NyxTrace',       path: '/about',      icon: Info            },
];

interface AppLayoutProps {
  children: React.ReactNode;
}

export const AppLayout: React.FC<AppLayoutProps> = ({ children }) => {
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [mlStatus, setMlStatus] = useState<MLStatus | null>(null);
  const [graphStatus, setGraphStatus] = useState<GraphStatus | null>(null);
  const [riskStatus, setRiskStatus] = useState<RiskReadiness | null>(null);
  const [backendAvailable, setBackendAvailable] = useState(false);

  useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    let active = true;
    const refresh = async () => {
      try {
        const [health, ml, graph, risk] = await Promise.all([
          api.health.check(),
          api.ml.status(),
          api.graph.status(),
          api.risk.readiness().catch(() => null),
        ]);
        if (!active) return;
        setBackendAvailable(Boolean(health));
        setMlStatus(ml.data ?? null);
        setGraphStatus(graph.data ?? null);
        setRiskStatus(risk?.data ?? null);
      } catch {
        if (active) {
          setBackendAvailable(false);
          setMlStatus(null);
          setGraphStatus(null);
          setRiskStatus(null);
        }
      }
    };
    void refresh();
    const interval = window.setInterval(() => void refresh(), 5000);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  const current = NAV_ITEMS.find(item => item.path === location.pathname);

  const nav = (
    <ul className="space-y-1">
      {NAV_ITEMS.map(({ label, path, icon: Icon }) => {
        const active = location.pathname === path;
        return (
          <li key={path}>
            <Link
              to={path}
              title={collapsed ? label : undefined}
              aria-current={active ? 'page' : undefined}
              className={cn(
                'group relative flex items-center gap-3 rounded-lg px-3 py-2.5 text-[13.5px] font-medium transition-colors duration-150',
                active
                  ? 'bg-brand-light text-brand-deep'
                  : 'text-muted hover:bg-mist hover:text-ink',
                collapsed && 'justify-center px-2',
              )}
            >
              <Icon
                className={cn(
                  'h-[18px] w-[18px] flex-shrink-0 transition-colors',
                  active ? 'text-brand' : 'text-muted/80 group-hover:text-ink',
                )}
                strokeWidth={1.75}
              />
              {!collapsed && <span className="truncate">{label}</span>}
            </Link>
          </li>
        );
      })}
    </ul>
  );

  const statusPanel = (
    <div className="space-y-2.5">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs text-muted">Backend API</span>
        <StatusBadge status={backendAvailable ? 'operational' : 'error'} label={backendAvailable ? 'Operational' : 'Offline'} />
      </div>
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs text-muted">ML Pipeline</span>
        <StatusBadge
          status={mlStatus?.status === 'completed' ? 'operational' : 'inactive'}
          label={mlStatus?.status === 'completed' ? 'Ready' : mlStatus?.status === 'stale' ? 'Stale' : mlStatus?.status === 'running' ? 'Training' : 'Not Trained'}
        />
      </div>
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs text-muted">Graph Engine</span>
        <StatusBadge
          status={graphStatus?.status === 'ready' ? 'operational' : 'inactive'}
          label={graphStatus?.status === 'ready' ? 'Ready' : graphStatus?.status === 'stale' ? 'Stale' : graphStatus?.status === 'running' ? 'Building' : 'Not Built'}
        />
      </div>
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs text-muted">Risk Engine</span>
        <StatusBadge
          status={riskStatus?.compatible ? 'operational' : 'inactive'}
          label={riskStatus?.compatible ? 'Ready' : 'Not Ready'}
        />
      </div>
    </div>
  );

  return (
    <div className="flex h-screen overflow-hidden bg-paper">
      {mobileOpen && (
        <button
          type="button"
          aria-label="Close navigation"
          onClick={() => setMobileOpen(false)}
          className="fixed inset-0 z-30 bg-ink/25 backdrop-blur-[2px] lg:hidden"
        />
      )}

      {/* ── Sidebar (desktop) ── */}
      <aside
        className={cn(
          'hidden flex-shrink-0 flex-col border-r border-line bg-white transition-[width] duration-200 lg:flex',
          collapsed ? 'w-[76px]' : 'w-[264px]',
        )}
      >
        <div className={cn('flex h-[68px] flex-shrink-0 items-center gap-3 border-b border-line px-5', collapsed && 'justify-center px-0')}>
          <div className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-[10px] bg-brand">
            <Activity className="h-[18px] w-[18px] text-white" strokeWidth={2} />
          </div>
          {!collapsed && (
            <div className="min-w-0">
              <p className="text-[15px] font-semibold leading-none tracking-tight text-ink">NyxTrace</p>
              <p className="mt-1 text-[10px] font-medium uppercase tracking-[0.14em] text-muted">Financial Intelligence</p>
            </div>
          )}
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-5">
          {!collapsed && <p className="mb-3 px-3 section-label">Navigation</p>}
          {nav}
        </nav>

        {!collapsed && (
          <div className="border-t border-line px-5 py-4">
            <p className="mb-3 section-label">System Status</p>
            {statusPanel}
          </div>
        )}

        <button
          onClick={() => setCollapsed(c => !c)}
          className="hidden h-11 items-center justify-center gap-2 border-t border-line text-xs font-medium text-muted transition-colors hover:bg-mist hover:text-ink lg:flex"
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed ? <PanelLeftOpen className="h-4 w-4" strokeWidth={1.75} /> : <PanelLeftClose className="h-4 w-4" strokeWidth={1.75} />}
          {!collapsed && <span>Collapse</span>}
        </button>
      </aside>

      {/* ── Sidebar (mobile drawer) ── */}
      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-40 flex w-[280px] flex-col border-r border-line bg-white transition-transform duration-200 lg:hidden',
          mobileOpen ? 'translate-x-0' : '-translate-x-full',
        )}
      >
        <div className="flex h-[68px] items-center justify-between border-b border-line px-5">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-[10px] bg-brand">
              <Activity className="h-[18px] w-[18px] text-white" strokeWidth={2} />
            </div>
            <div>
              <p className="text-[15px] font-semibold leading-none tracking-tight text-ink">NyxTrace</p>
              <p className="mt-1 text-[10px] font-medium uppercase tracking-[0.14em] text-muted">Financial Intelligence</p>
            </div>
          </div>
          <button onClick={() => setMobileOpen(false)} aria-label="Close navigation" className="btn-ghost p-2">
            <X className="h-4 w-4" strokeWidth={1.75} />
          </button>
        </div>
        <nav className="flex-1 overflow-y-auto px-3 py-5">{nav}</nav>
        <div className="border-t border-line px-5 py-4">
          <p className="mb-3 section-label">System Status</p>
          {statusPanel}
        </div>
      </aside>

      {/* ── Main column ── */}
      <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
        <header className="flex h-[68px] flex-shrink-0 items-center gap-3 border-b border-line bg-white px-4 sm:px-6">
          <button
            onClick={() => setMobileOpen(true)}
            className="btn-ghost -ml-1 p-2 lg:hidden"
            aria-label="Open navigation"
          >
            <Menu className="h-5 w-5" strokeWidth={1.75} />
          </button>

          <div className="min-w-0 flex-1">
            <p className="truncate text-[13.5px] font-medium text-ink">{current?.label ?? 'NyxTrace'}</p>
            <p className="hidden text-2xs text-muted sm:block">Elliptic++ financial crime intelligence</p>
          </div>

          <div className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full border border-line bg-mist">
            <span className="text-[11px] font-semibold tracking-wide text-brand-deep">NT</span>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto">
          <div className="mx-auto w-full max-w-[1200px] px-4 py-6 sm:px-6 sm:py-8">{children}</div>
        </main>
      </div>
    </div>
  );
};
