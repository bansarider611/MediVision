import { CircleAlert, CircleCheck, CircleDashed, LoaderCircle, type LucideIcon } from 'lucide-react'
import { backendStatusLabel } from '@/hooks/useBackendStatus'
import { cn } from '@/lib/cn'
import type { BackendStatus } from '@/types/analysis'

const presentation: Record<BackendStatus, { icon: LucideIcon; tone: string }> = {
  'not-configured': { icon: CircleDashed, tone: 'text-ink-soft' },
  unchecked: { icon: CircleDashed, tone: 'text-ink-soft' },
  checking: { icon: LoaderCircle, tone: 'text-ink-soft' },
  online: { icon: CircleCheck, tone: 'text-ok' },
  offline: { icon: CircleAlert, tone: 'text-danger' },
}

/** Backend status: always an icon plus a text label, never colour alone. */
export function StatusChip({ status, className }: { status: BackendStatus; className?: string }) {
  const { icon: Icon, tone } = presentation[status]
  return (
    <span className={cn('inline-flex items-center gap-2 text-[0.875rem] font-medium', tone, className)}>
      <Icon aria-hidden="true" className={cn('size-4', status === 'checking' && 'animate-spin motion-reduce:animate-none')} />
      {backendStatusLabel[status]}
    </span>
  )
}
