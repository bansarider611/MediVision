import type { ReactNode } from 'react'

/** Title block used at the top of every workspace page. */
export function PageHeader({
  title,
  description,
  action,
}: {
  title: string
  description?: string
  action?: ReactNode
}) {
  return (
    <header className="flex flex-col gap-4 border-b border-abyss/12 pb-6 sm:flex-row sm:items-end sm:justify-between">
      <div className="min-w-0 break-words">
        <h1 className="font-display text-[clamp(1.75rem,3vw,2.5rem)] font-semibold tracking-tight text-abyss">
          {title}
        </h1>
        {description && <p className="mt-2 max-w-xl text-[0.9375rem] leading-relaxed text-ink-soft">{description}</p>}
      </div>
      {action}
    </header>
  )
}
