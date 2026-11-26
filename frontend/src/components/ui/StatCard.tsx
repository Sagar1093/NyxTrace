import React from 'react';
import { cn } from '@/utils';

interface StatCardProps {
  label: string;
  value: React.ReactNode;
  subtext?: string;
  icon?: React.ReactNode;
  className?: string;
  valueClassName?: string;
}

export const StatCard: React.FC<StatCardProps> = ({
  label,
  value,
  subtext,
  icon,
  className,
  valueClassName,
}) => (
  <div className={cn('stat-card group transition-shadow duration-200 hover:shadow-lift', className)}>
    <div className="flex items-start justify-between gap-3">
      <span className="section-label">{label}</span>
      {icon && (
        <span className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-brand-tint text-brand transition-colors group-hover:bg-brand-light">
          {icon}
        </span>
      )}
    </div>
    <div className={cn('metric-value mt-4', valueClassName)}>{value}</div>
    {subtext && <p className="mt-2 text-xs leading-relaxed text-muted">{subtext}</p>}
  </div>
);
