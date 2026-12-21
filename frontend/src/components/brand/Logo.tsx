import { cn } from '@/lib/cn'

type Tone = 'dark' | 'light'

/** Focus Frame mark: four viewfinder brackets, optical lens ring, Warm Sand scan line. */
export function LogoMark({ className, tone = 'dark' }: { className?: string; tone?: Tone }) {
  const ink = tone === 'dark' ? 'var(--color-abyss)' : 'var(--color-porcelain)'
  return (
    <svg
      viewBox="0 0 32 32"
      fill="none"
      aria-hidden="true"
      focusable="false"
      className={cn('size-8 shrink-0', className)}
    >
      <path
        d="M3 10V3h7M22 3h7v7M29 22v7h-7M10 29H3v-7"
        stroke={ink}
        strokeWidth="1.75"
        strokeLinecap="square"
      />
      <circle cx="16" cy="16" r="7" stroke={ink} strokeWidth="1.5" />
      <line
        className="logo-scan"
        x1="5"
        y1="16"
        x2="27"
        y2="16"
        stroke="var(--color-sand)"
        strokeWidth="1"
      />
      <circle cx="16" cy="16" r="2" fill={ink} />
    </svg>
  )
}

interface LogoProps {
  tone?: Tone
  className?: string
  /** Visible wordmark text size class. */
  wordmarkClassName?: string
}

/** Mark + "Medi" (Manrope) + "vision" (Instrument Serif italic). */
export function Logo({ tone = 'dark', className, wordmarkClassName }: LogoProps) {
  return (
    <span
      className={cn(
        'group inline-flex items-center gap-2.5',
        tone === 'dark' ? 'text-abyss' : 'text-porcelain',
        className,
      )}
    >
      <LogoMark tone={tone} />
      <span className={cn('text-[1.35rem] leading-none tracking-tight', wordmarkClassName)}>
        <span className="font-display font-semibold">Medi</span>
        <span className="font-serif font-normal italic">vision</span>
      </span>
    </span>
  )
}
