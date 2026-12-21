import { useRef } from 'react'
import { gsap, useGSAP } from '@/lib/gsap'
import { LogoMark } from '@/components/brand/Logo'
import { useIntro } from './intro-context'

/** Opening reveal: the lens ring settles, a sand scan line sweeps, the curtain lifts. */
export function Preloader() {
  const { shouldPlay, introDone, finish } = useIntro()
  const root = useRef<HTMLDivElement>(null)

  useGSAP(
    () => {
      if (!shouldPlay || introDone) return
      const timeline = gsap.timeline({ onComplete: finish })
      timeline
        .from('[data-intro-mark]', { scale: 0.86, opacity: 0, duration: 0.7, ease: 'power3.out' })
        .fromTo(
          '[data-intro-line]',
          { scaleX: 0, transformOrigin: 'left center' },
          { scaleX: 1, duration: 0.8, ease: 'power2.inOut' },
          '-=0.2',
        )
        .to('[data-intro-content]', { opacity: 0, duration: 0.3, ease: 'power1.in' }, '+=0.1')
        .to(root.current, { yPercent: -100, duration: 0.9, ease: 'expo.inOut' }, '-=0.1')
    },
    { scope: root },
  )

  if (!shouldPlay || introDone) return null

  return (
    <div
      ref={root}
      aria-hidden="true"
      data-surface="dark"
      className="fixed inset-0 z-[100] grid place-items-center bg-abyss"
    >
      <div data-intro-content className="flex w-56 flex-col items-center gap-6">
        <div data-intro-mark>
          <LogoMark tone="light" className="size-16" />
        </div>
        <div data-intro-line className="h-px w-full bg-sand" />
        <p className="text-eyebrow font-medium uppercase tracking-[0.22em] text-sage">Medical image intelligence</p>
      </div>
    </div>
  )
}
