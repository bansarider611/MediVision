import { ButtonLink } from '@/components/ui/Button'
import { Eyebrow } from '@/components/ui/Eyebrow'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'

export default function NotFoundPage() {
  useDocumentTitle('Page not found')
  return (
    <section className="shell grid min-h-[70svh] items-center gap-10 py-16 lg:grid-cols-12">
      <div className="lg:col-span-7">
        <Eyebrow>Page not found</Eyebrow>
        <h1 aria-label="404 — Page not found" className="mt-5 font-display text-[clamp(5rem,18vw,13rem)] font-semibold leading-[0.85] tracking-[-0.05em] text-abyss">
          4
          <span className="relative mx-[0.04em] inline-block align-baseline">
            <svg viewBox="0 0 100 100" className="inline-block size-[0.72em] translate-y-[0.06em]" fill="none" aria-hidden="true" focusable="false">
              <circle cx="50" cy="50" r="42" stroke="currentColor" strokeWidth="5" />
              <line x1="4" y1="50" x2="96" y2="50" stroke="var(--color-sand)" strokeWidth="2.5" />
            </svg>
          </span>
          4
        </h1>
        <p className="mt-6 font-serif text-3xl italic text-teal-ink">This frame is empty.</p>
      </div>
      <div className="lg:col-span-5">
        <p className="max-w-sm text-lead text-ink-soft">
          The page you’re looking for doesn’t exist, or it has moved. Head back and pick up where you left off.
        </p>
        <div className="mt-8 flex flex-col gap-3 sm:flex-row">
          <ButtonLink to="/" size="lg" arrow>
            Return home
          </ButtonLink>
          <ButtonLink to="/app/analyze" variant="secondary" size="lg">
            Begin analysis
          </ButtonLink>
        </div>
      </div>
    </section>
  )
}
