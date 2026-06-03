import { cn } from '../../lib/cn'
import { InputHTMLAttributes, forwardRef } from 'react'

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        'w-full h-10 px-3 bg-white border border-border rounded text-sm text-text-primary placeholder:text-text-muted',
        'focus:outline-none focus:border-mundyr focus:ring-2 focus:ring-mundyr/15',
        'transition-colors duration-200',
        className
      )}
      {...props}
    />
  )
)

Input.displayName = 'Input'
