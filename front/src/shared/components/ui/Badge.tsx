import { cn } from '../../lib/cn'
import { HTMLAttributes } from 'react'

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: 'category' | 'admin' | 'teacher' | 'count' | 'pending' | 'approved' | 'rejected'
    | 'unit' | 'position' | 'action' | 'area'
}

const variantStyles: Record<string, string> = {
  category: 'bg-gold text-text-primary',
  admin:    'bg-mundyr text-white',
  teacher:  'bg-step text-white',
  count:    'bg-bg-muted text-text-secondary',
  pending:  'bg-gold/20 text-[#8a5700] border border-gold/40',
  approved: 'bg-wave/20 text-[#034a57] border border-wave/40',
  rejected: 'bg-marun/20 text-marun border border-marun/30',
  unit:     'bg-sky text-white',
  position: 'bg-marun text-white',
  action:   'bg-gold text-text-primary',
  area:     'bg-wave text-white',
}

export const Badge = ({ className, variant = 'category', children, ...props }: BadgeProps) => (
  <span
    className={cn(
      'inline-block text-[11px] font-semibold uppercase tracking-wider rounded-sm px-2 py-0.5',
      variantStyles[variant],
      className
    )}
    {...props}
  >
    {children}
  </span>
)
