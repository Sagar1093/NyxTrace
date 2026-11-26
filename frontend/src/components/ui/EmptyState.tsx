import React from 'react';
import { cn } from '@/utils';

interface EmptyStateProps {
  icon: React.ReactNode;
  title: string;
  description: string;
  action?: React.ReactNode;
  className?: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon,
  title,
  description,
  action,
  className,
}) => (
  <div className={cn('empty-state', className)}>
    <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl border border-line bg-mist text-muted">
      {icon}
    </div>
    <h3 className="text-sm font-semibold text-ink">{title}</h3>
    <p className="mt-1.5 max-w-sm text-[13px] leading-relaxed text-muted">{description}</p>
    {action && <div className="mt-5">{action}</div>}
  </div>
);
