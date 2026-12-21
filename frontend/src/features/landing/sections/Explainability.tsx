import { useState } from 'react'
import { RotateCcw, ScanSearch } from 'lucide-react'
import { Eyebrow } from '@/components/ui/Eyebrow'
import { MaskLines } from '@/components/motion/MaskLines'
import { CompareSlider } from '@/components/xray/CompareSlider'
import { cn } from '@/lib/cn'

const notes = [
  { id: 'A', text: 'This illustrated overlay demonstrates the comparison tool. A real Grad-CAM map uses gradient-weighted feature activations.' },
  { id: 'B', text: 'Drag the divider, or focus it and use the arrow keys, to compare the two views.' },
  { id: 'C', text: 'Enable the loupe to magnify detail under your pointer.' },
]

function Illustration({ overlay = false }: { overlay?: boolean }) {
  return <div className="relative size-full bg-[#10252d]">
    <img src="/images/medivision-hero.webp" loading="lazy" width={1120} height={1400}
      alt="" className="size-full object-contain" draggable={false} />
    {overlay && <div aria-hidden="true" className="absolute inset-0" style={{ background: 'radial-gradient(ellipse at 54% 44%, rgb(236 164 87 / .72), rgb(179 102 74 / .45) 14%, transparent 32%)', mixBlendMode: 'screen' }} />}
  </div>
}

export function Explainability() {
  const [position, setPosition] = useState(50)
  const [loupe, setLoupe] = useState(false)

  return (
    <section id="explainability" aria-labelledby="explain-title" className="py-16 lg:py-24">
      <div className="shell">
        <div className="grid gap-10 lg:grid-cols-12 lg:items-end">
          <div className="lg:col-span-7">
            <div data-reveal>
              <Eyebrow>Explainability</Eyebrow>
            </div>
            <MaskLines
              onScroll
              className="mt-5 font-display text-h2 font-semibold text-abyss"
              lines={[
                <span id="explain-title" key="a">
                  Compare the image
                </span>,
                <span key="b">
                  with the <span className="font-serif font-normal italic text-teal-ink">attention.</span>
                </span>,
              ]}
            />
          </div>
          <p data-reveal className="max-w-md text-lead text-ink-soft lg:col-span-4 lg:col-start-9">
            Grad-CAM highlights regions associated with a model’s prediction. It does not establish clinical reasoning
            or a diagnosis.
          </p>
        </div>

        <div className="mt-8 grid gap-8 lg:mt-12 lg:grid-cols-12 lg:gap-10">
          <div data-reveal className="lg:col-span-8">
            <p className="mb-3 text-sm font-semibold text-teal-ink">Illustrative demo — not a model result</p>
            <CompareSlider
              className="aspect-[4/3] w-full shadow-[0_30px_60px_-34px_rgba(25,43,53,0.6)]"
              label="Compare the illustration and example color overlay"
              beforeLabel="Illustration"
              afterLabel="Example overlay"
              value={position}
              onValueChange={setPosition}
              loupe={loupe}
              before={<Illustration />}
              after={<Illustration overlay />}
            />
            <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
              <p className="text-[0.8125rem] text-ink-soft">
                <span className="font-medium text-abyss">Conceptual demonstration.</span> Synthetic X-ray artwork and a decorative colour overlay, not a clinical image or model output.
              </p>
              <div className="flex gap-2">
                <button
                  type="button"
                  aria-pressed={loupe}
                  onClick={() => setLoupe((v) => !v)}
                  className={cn(
                    'inline-flex h-11 items-center gap-2 border px-4 text-sm font-medium transition-colors',
                    loupe ? 'border-abyss bg-abyss text-porcelain' : 'border-abyss/35 text-abyss hover:border-abyss',
                  )}
                >
                  <ScanSearch aria-hidden="true" className="size-4" />
                  Loupe
                </button>
                <button
                  type="button"
                  onClick={() => setPosition(50)}
                  className="inline-flex h-11 items-center gap-2 border border-abyss/35 px-4 text-sm font-medium text-abyss transition-colors hover:border-abyss"
                >
                  <RotateCcw aria-hidden="true" className="size-4" />
                  Reset
                </button>
              </div>
            </div>
          </div>

          <ol className="lg:col-span-4">
            {notes.map((note) => (
              <li
                key={note.id}
                data-reveal
                className="grid grid-cols-[2rem_1fr] gap-3 border-t border-abyss/15 py-5 first:border-t-0 first:pt-0"
              >
                <span className="font-serif text-2xl italic leading-none text-teal-muted">{note.id}</span>
                <p className="text-[0.9375rem] leading-relaxed text-ink-soft">{note.text}</p>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  )
}
