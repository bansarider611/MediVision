import { useEffect, useRef } from 'react'
import { ScrollTrigger } from '@/lib/gsap'
import { useScrollReveal } from '@/hooks/useScrollReveal'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { OpeningReveal } from '@/components/motion/OpeningReveal'
import { Hero } from '@/features/landing/sections/Hero'
import { Manifesto } from '@/features/landing/sections/Manifesto'
import { HowItWorks } from '@/features/landing/sections/HowItWorks'
import { Explainability } from '@/features/landing/sections/Explainability'
import { Architecture } from '@/features/landing/sections/Architecture'
import { WorkspacePreview } from '@/features/landing/sections/WorkspacePreview'
import { Limitations } from '@/features/landing/sections/Limitations'
import { ClosingCta } from '@/features/landing/sections/ClosingCta'

export default function HomePage() {
  useDocumentTitle('MediVision')
  const root = useRef<HTMLDivElement>(null)
  useScrollReveal(root)

  // Re-measure trigger positions once web fonts have settled the layout.
  useEffect(() => {
    let cancelled = false
    document.fonts.ready.then(() => {
      if (!cancelled) ScrollTrigger.refresh()
    })
    return () => {
      cancelled = true
    }
  }, [])

  return (
    <div ref={root}>
      <OpeningReveal />
      <Hero />
      <Manifesto />
      <HowItWorks />
      <Explainability />
      <Architecture />
      <WorkspacePreview />
      <Limitations />
      <ClosingCta />
    </div>
  )
}
