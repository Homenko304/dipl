import { cn } from '../../lib/cn'

export const Spinner = ({ className }: { className?: string }) => (
  <div
    className={cn(
      'animate-spin rounded-full border-2 border-bg-muted border-t-gold',
      'w-6 h-6',
      className
    )}
  />
)

export const PageSpinner = () => (
  <div className="flex items-center justify-center min-h-[200px]">
    <Spinner className="w-10 h-10" />
  </div>
)
