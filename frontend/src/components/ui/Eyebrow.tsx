import type { ReactNode } from 'react'
import { cn } from '@/lib/cn'

/** Figure-number style section label with a fine Warm Sand rule. */
export function Eyebrow({
  children,
  tone = 'light',
  className,
}: {
  children: ReactNode
  tone?: 'light' | 'dark'
  className?: string
}) {
  return (
    <p
      className={cn(
        'flex items-center gap-3 text-eyebrow font-medium uppercase tracking-[0.14em]',
        tone === 'light' ? 'text-teal-ink' : 'text-sage',
        className,
      )}
    >
      <span aria-hidden="true" className="h-px w-8 bg-sand" />
      {children}
    </p>
  )
}
