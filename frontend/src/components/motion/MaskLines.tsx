import { useRef, type ReactNode } from 'react'
import { gsap, useGSAP, NO_PREFERENCE_MOTION } from '@/lib/gsap'

interface MaskLinesProps {
  lines: ReactNode[]
  as?: 'h1' | 'h2' | 'h3'
  className?: string
  /** Animate on scroll instead of on load. */
  onScroll?: boolean
  /** Hold the lines hidden until true (e.g. until the intro has finished). */
  ready?: boolean
  delay?: number
}

/**
 * Mask-based headline reveal: each line slides up from behind its own
 * overflow mask. With reduced motion the text is simply visible.
 */
export function MaskLines({
  lines,
  as: Tag = 'h2',
  className,
  onScroll = false,
  ready = true,
  delay = 0,
}: MaskLinesProps) {
  const root = useRef<HTMLDivElement>(null)

  useGSAP(
    () => {
      const container = root.current
      if (!container) return
      const targets = container.querySelectorAll<HTMLElement>('[data-mask-line]')
      const mm = gsap.matchMedia()
      mm.add(NO_PREFERENCE_MOTION, () => {
        if (!ready) return
        gsap.fromTo(
          targets,
          { yPercent: 78, opacity: 0.3 },
          {
            yPercent: 0,
            opacity: 1,
            duration: 0.95,
            delay,
            stagger: 0.12,
            ease: 'expo.out',
            scrollTrigger: onScroll
              ? { trigger: container, start: 'top 91%', once: true }
              : undefined,
          },
        )
      })
      return () => mm.revert()
    },
    { scope: root, dependencies: [ready], revertOnUpdate: true },
  )

  return (
    <div ref={root}>
      <Tag className={className}>
        {lines.map((line, index) => (
          <span key={index} className="-mb-[0.14em] block overflow-hidden pb-[0.14em] pr-[0.08em]">
            <span data-mask-line className="block will-change-transform">
              {line}
            </span>
          </span>
        ))}
      </Tag>
    </div>
  )
}
