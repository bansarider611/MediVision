import type { PointerEvent } from 'react'
import { ScanLine, Layers3, ShieldCheck } from 'lucide-react'
import { ButtonLink } from '@/components/ui/Button'
import { ImagingExhibit } from '@/components/xray/ImagingExhibit'

const traits = [
  { icon: ScanLine, title: 'Chest X-ray', detail: 'Binary classification' },
  { icon: Layers3, title: 'Grad-CAM', detail: 'Visual explainability' },
  { icon: ShieldCheck, title: 'Research only', detail: 'Not a diagnostic tool' },
]

function magnet(event: PointerEvent<HTMLDivElement>) {
  if (event.pointerType !== 'mouse' || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const links = event.currentTarget.querySelectorAll<HTMLAnchorElement>('a')
  links.forEach(link => {
    const rect = link.getBoundingClientRect()
    const inside = event.clientX >= rect.left && event.clientX <= rect.right && event.clientY >= rect.top && event.clientY <= rect.bottom
    link.style.setProperty('--mag-x', inside ? `${((event.clientX-rect.left)/rect.width-.5)*12}px` : '0px')
    link.style.setProperty('--mag-y', inside ? `${((event.clientY-rect.top)/rect.height-.5)*8}px` : '0px')
  })
}
function releaseMagnet(event: PointerEvent<HTMLDivElement>) {
  event.currentTarget.querySelectorAll<HTMLAnchorElement>('a').forEach(link => {
    link.style.setProperty('--mag-x', '0px'); link.style.setProperty('--mag-y', '0px')
  })
}
export function Hero() {
  return (
    <section aria-labelledby="hero-title" className="hero-section relative overflow-hidden">
      <div className="shell hero-grid grid items-center gap-8 pb-7 pt-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,0.93fr)] lg:gap-14 lg:pt-5">
        <div className="relative z-10 min-w-0 hero-copy">
          <p className="hero-enter flex items-center gap-3 text-xs font-semibold uppercase tracking-[0.18em] text-teal-ink">
            <span className="h-px w-9 bg-teal-ink" aria-hidden="true" /> Explainable medical AI
          </p>
          <h1 id="hero-title" className="hero-headline mt-5 font-display font-semibold text-abyss">
            <span className="hero-headline-line block"><span>See what</span></span>
            <span className="hero-headline-line block"><span>the model</span></span>
            <span className="hero-headline-line block font-serif font-normal italic text-teal-ink"><span>sees.</span></span>
          </h1>
          <p className="hero-description mt-5 max-w-[32rem] text-[clamp(1rem,1.25vw,1.15rem)] leading-relaxed text-ink-soft">
            Explore chest X-ray classification through the lens of explainable AI. Inspect the original image, the model’s output and the Grad-CAM view — together.
          </p>
          <div className="hero-actions mt-6 flex flex-wrap gap-3 sm:items-center" onPointerMove={magnet} onPointerLeave={releaseMagnet}>
            <ButtonLink to="/app/analyze" size="lg" arrow>Begin analysis</ButtonLink>
            <ButtonLink to="/#explainability" variant="secondary" size="lg">Explore Grad-CAM</ButtonLink>
          </div>
          <p className="hero-note mt-4 text-sm leading-relaxed text-ink-soft">Educational use only. Not for clinical diagnosis. No sign-in required.</p>
        </div>
        <ImagingExhibit />
      </div>
      <div className="hero-traits shell border-y border-abyss/15">
        <dl className="grid grid-cols-1 divide-y divide-abyss/12 sm:grid-cols-3 sm:divide-x sm:divide-y-0">
          {traits.map(({icon: Icon, title, detail}) => (
            <div key={title} className="flex items-center gap-3 py-4 sm:px-5 sm:first:pl-0">
              <Icon className="size-5 shrink-0 text-teal-ink" strokeWidth={1.5} aria-hidden="true" />
              <div><dt className="text-sm font-semibold text-abyss">{title}</dt><dd className="mt-0.5 text-xs text-ink-soft">{detail}</dd></div>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}
