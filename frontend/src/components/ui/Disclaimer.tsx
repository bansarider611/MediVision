import { Info } from 'lucide-react'
import { cn } from '@/lib/cn'

export const DISCLAIMER_SHORT =
  'Educational and research use only. Not a medical device and not for clinical diagnosis.'

export function Disclaimer({
  tone = 'light',
  className,
  children = DISCLAIMER_SHORT,
}: {
  tone?: 'light' | 'dark'
  className?: string
  children?: string
}) {
  return (
    <p
      className={cn(
        'flex items-start gap-2.5 text-[0.8125rem] leading-5',
        tone === 'light' ? 'text-ink-soft' : 'text-sage',
        className,
      )}
    >
      <Info aria-hidden="true" className="mt-0.5 size-4 shrink-0" />
      <span>{children}</span>
    </p>
  )
}
