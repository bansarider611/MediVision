import type { ReactNode } from 'react'
import type { LucideIcon } from 'lucide-react'
import { cn } from '@/lib/cn'

interface EmptyStateProps {
  icon: LucideIcon
  title: string
  description: string
  action?: ReactNode
  className?: string
}

/** Calm, actionable empty state: icon in a fine-ruled frame, one sentence, one action. */
export function EmptyState({ icon: Icon, title, description, action, className }: EmptyStateProps) {
  return (
    <div className={cn('workspace-panel mt-5 flex flex-col items-start gap-4 p-6 sm:p-8', className)}>
      <span className="relative grid size-14 place-items-center border border-abyss/20 text-teal-ink">
        <span aria-hidden="true" className="absolute -left-px -top-px size-2 border-l border-t border-sand" />
        <span aria-hidden="true" className="absolute -bottom-px -right-px size-2 border-b border-r border-sand" />
        <Icon aria-hidden="true" className="size-6" strokeWidth={1.5} />
      </span>
      <div className="max-w-md">
        <h2 className="font-display text-xl font-semibold tracking-tight text-abyss">{title}</h2>
        <p className="mt-2 text-[0.9375rem] leading-relaxed text-ink-soft">{description}</p>
      </div>
      {action}
    </div>
  )
}
