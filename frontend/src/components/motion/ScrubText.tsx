import { useRef } from 'react'
import { gsap, useGSAP, NO_PREFERENCE_MOTION } from '@/lib/gsap'

/** Readable throughout the scroll; a restrained motion accent only. */
export function ScrubText({ text, className }: { text: string; className?: string }) {
  const root = useRef<HTMLParagraphElement>(null)
  useGSAP(() => {
    const mm = gsap.matchMedia()
    mm.add(NO_PREFERENCE_MOTION, () => {
      gsap.from(root.current, { y: 24, duration: .9, ease: 'power2.out',
        scrollTrigger: { trigger: root.current, start: 'top 90%', once: true } })
    })
    return () => mm.revert()
  }, { scope: root })
  return <p ref={root} className={className}>{text}</p>
}
