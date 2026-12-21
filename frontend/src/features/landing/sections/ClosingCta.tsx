import { MaskLines } from '@/components/motion/MaskLines'
import { ButtonLink } from '@/components/ui/Button'
import { Disclaimer } from '@/components/ui/Disclaimer'

export function ClosingCta() {
  return (
    <section
      aria-labelledby="closing-title"
      data-surface="dark"
      className="texture-grain relative overflow-hidden bg-rose-taupe py-16 text-white lg:py-24"
    >
      <span aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0 opacity-60" />
      {/* a single slow scanning line */}
      <span aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden">
        <span className="sweep absolute inset-0 border-b border-sand/50 bg-gradient-to-b from-transparent to-sand/10" />
      </span>

      <div className="shell relative">
        <MaskLines
          onScroll
          className="max-w-5xl font-display text-[clamp(2.75rem,9vw,8rem)] font-semibold leading-[0.95] tracking-[-0.04em]"
          lines={[
            <span id="closing-title" key="a">
              Look closer.
            </span>,
            <span key="b" className="font-serif font-normal italic text-vanilla">
              Ask why.
            </span>,
          ]}
        />
        <div data-reveal className="mt-10 flex flex-col gap-8 sm:flex-row sm:items-center">
          <ButtonLink to="/app/analyze" variant="light" size="lg" arrow>
            Begin analysis
          </ButtonLink>
          <Disclaimer tone="dark" className="max-w-xs !text-white" />
        </div>
      </div>
    </section>
  )
}
