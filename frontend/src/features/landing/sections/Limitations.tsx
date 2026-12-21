import { Eyebrow } from '@/components/ui/Eyebrow'
import { MaskLines } from '@/components/motion/MaskLines'
import { limitations } from '../data/content'

export function Limitations() {
  return (
    <section id="limitations" aria-labelledby="limits-title" className="py-16 lg:py-24">
      <div className="shell grid gap-12 lg:grid-cols-12 lg:gap-16">
        <div className="lg:col-span-5">
          <div className="lg:sticky lg:top-28">
            <div data-reveal>
              <Eyebrow>Limitations</Eyebrow>
            </div>
            <MaskLines
              onScroll
              className="mt-5 font-display text-h2 font-semibold text-abyss"
              lines={[
                <span id="limits-title" key="a">
                  Know the edges
                </span>,
                <span key="b">
                  of the <span className="font-serif font-normal italic text-teal-ink">instrument.</span>
                </span>,
              ]}
            />
            <p data-reveal className="mt-6 max-w-sm text-lead text-ink-soft">
              Every instrument has limits. Reading them is part of using it well.
            </p>
          </div>
        </div>

        <ol className="lg:col-span-7">
          {limitations.map((item, index) => (
            <li
              key={item.title}
              data-reveal
              className="grid grid-cols-[3.5rem_1fr] gap-4 border-t border-abyss/15 py-7 last:border-b sm:grid-cols-[4.5rem_1fr]"
            >
              <span className="font-serif text-4xl italic leading-none text-teal-muted sm:text-5xl">{index + 1}</span>
              <div>
                <h3 className="font-display text-xl font-semibold tracking-tight text-abyss">{item.title}</h3>
                <p className="mt-2 max-w-xl text-[0.9375rem] leading-relaxed text-ink-soft">{item.body}</p>
              </div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
