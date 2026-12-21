import type { RefObject } from 'react'
import { gsap, useGSAP, NO_PREFERENCE_MOTION } from '@/lib/gsap'

/**
 * Scroll-triggered entrance for every `[data-reveal]` element inside `scope`.
 * Optional `data-reveal-delay` (seconds). Runs once per element, never
 * hijacks scrolling, is fully reverted on unmount and is skipped entirely
 * for visitors who prefer reduced motion (content is simply visible).
 */
export function useScrollReveal(scope: RefObject<HTMLElement | null>) {
  useGSAP(
    () => {
      const root = scope.current
      if (!root) return
      const mm = gsap.matchMedia()
      mm.add(NO_PREFERENCE_MOTION, () => {
        root.querySelectorAll<HTMLElement>('[data-reveal]').forEach((element) => {
          gsap.from(element, {
            y: 36,
            opacity: 0.55,
            duration: 0.85,
            delay: Math.min(0.2, Number(element.dataset.revealDelay ?? 0)),
            ease: 'power3.out',
            scrollTrigger: { trigger: element, start: 'top 90%', once: true },
          })
        })
      })
      return () => mm.revert()
    },
    { scope },
  )
}
