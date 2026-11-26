import React from 'react';
import { cn } from '@/utils';

interface StatusBadgeProps {
  status: 'operational' | 'warning' | 'error' | 'pending' | 'inactive';
  label?: string;
  className?: string;
}

const statusConfig = {
  operational: { wrapper: 'bg-brand-light text-brand-deep', dot: 'bg-brand', label: 'Operational' },
  warning:     { wrapper: 'bg-warnSoft text-warn',          dot: 'bg-warn',  label: 'Warning'     },
  error:       { wrapper: 'bg-dangerSoft text-danger',      dot: 'bg-danger', label: 'Error'      },
  pending:     { wrapper: 'bg-mist text-muted',             dot: 'bg-sage',  label: 'Pending'     },
  inactive:    { wrapper: 'bg-mist text-muted',             dot: 'bg-muted/50', label: 'Inactive' },
};

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, label, className }) => {
  const config = statusConfig[status];
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-2xs font-medium',
        config.wrapper,
        className,
      )}
    >
      <span className={cn('h-1.5 w-1.5 flex-shrink-0 rounded-full', config.dot)} />
      {label ?? config.label}
    </span>
  );
};
