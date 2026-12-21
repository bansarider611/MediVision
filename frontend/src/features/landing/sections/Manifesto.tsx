import { Eyebrow } from '@/components/ui/Eyebrow'
import { MaskLines } from '@/components/motion/MaskLines'
import { ScrubText } from '@/components/motion/ScrubText'

const marginalia = [
  { n: 'i', title: 'A label is not an explanation', body: 'Knowing what a model decided says nothing about why.' },
  { n: 'ii', title: 'Attention is not diagnosis', body: 'A heatmap shows where a model looked, not what a clinician would find.' },
  { n: 'iii', title: 'Legibility invites scrutiny', body: 'A model you can inspect is a model you can question — and improve.' },
]

export function Manifesto() {
  return (
    <section id="platform" aria-labelledby="manifesto-title" className="relative overflow-hidden py-16 lg:py-24">
      <div className="shell relative grid gap-12 lg:grid-cols-12">
        <div className="lg:col-span-3">
          <div data-reveal className="lg:sticky lg:top-28">
            <Eyebrow>Why transparency</Eyebrow>
          </div>
        </div>

        <div className="lg:col-span-9">
          <MaskLines
            onScroll
            className="font-display text-h2 font-semibold text-abyss"
            lines={[
              <span id="manifesto-title" key="a">
                Beyond prediction.
              </span>,
              <span key="b">
                Towards <span className="font-serif font-normal italic text-teal-ink">understanding.</span>
              </span>,
            ]}
          />

          <div className="mt-9 grid gap-8 lg:mt-12 lg:grid-cols-9">
            <div className="lg:col-span-5">
              <ScrubText
                className="font-serif text-[clamp(1.6rem,2.6vw,2.4rem)] leading-[1.25] text-abyss"
                text="A confidence score describes the model’s certainty in its output. A heatmap shows regions associated with that output. Neither establishes a diagnosis."
              />
              <p data-reveal className="mt-8 max-w-md text-lead text-ink-soft">
                MediVision exists to make that gap visible — pairing a classification with a Grad-CAM view when returned, and
                with an honest account of what the model cannot know.
              </p>
            </div>

            <ol className="lg:col-span-4 lg:col-start-6">
              {marginalia.map((item) => (
                <li key={item.n} data-reveal className="grid grid-cols-[2.5rem_1fr] gap-4 border-t border-abyss/15 py-6 first:border-t-0 first:pt-0">
                  <span className="font-serif text-2xl italic text-teal-muted">{item.n}.</span>
                  <div>
                    <h3 className="font-display text-lg font-semibold tracking-tight text-abyss">{item.title}</h3>
                    <p className="mt-1.5 text-[0.9375rem] leading-relaxed text-ink-soft">{item.body}</p>
                  </div>
                </li>
              ))}
            </ol>
          </div>
        </div>
      </div>
    </section>
  )
}
