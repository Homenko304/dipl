import { cn } from '../../lib/cn'
import { ButtonHTMLAttributes, forwardRef } from 'react'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'accent' | 'outline' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'lg'
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={cn(
          'inline-flex items-center justify-center gap-2 font-semibold transition-all duration-200 rounded disabled:opacity-50 disabled:cursor-not-allowed',
          {
            'bg-mundyr text-white hover:bg-mundyr-dark': variant === 'primary',
            'bg-gold text-text-primary hover:bg-gold-dark': variant === 'accent',
            'border border-mundyr text-mundyr hover:bg-bg-muted': variant === 'outline',
            'text-text-secondary hover:bg-bg-muted': variant === 'ghost',
            'bg-marun text-white hover:opacity-90': variant === 'danger',
          },
          {
            'text-sm h-9 px-3': size === 'sm',
            'text-sm h-10 px-4': size === 'md',
            'text-base h-11 px-5': size === 'lg',
          },
          className
        )}
        {...props}
      />
    )
  }
)

Button.displayName = 'Button'
