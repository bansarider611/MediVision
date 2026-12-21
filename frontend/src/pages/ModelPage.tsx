import { useRef } from 'react'
import { Eyebrow } from '@/components/ui/Eyebrow'
import { ButtonLink } from '@/components/ui/Button'
import { useScrollReveal } from '@/hooks/useScrollReveal'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { modelFacts } from '@/features/model-info/modelFacts'
import { limitations } from '@/features/landing/data/content'

export default function ModelPage() {
  useDocumentTitle('Model & limitations')
  const root = useRef<HTMLDivElement>(null)
  useScrollReveal(root)

  return (
    <div ref={root} className="shell py-16 lg:py-24">
      <header className="max-w-3xl">
        <Eyebrow>Model information</Eyebrow>
        <h1 className="mt-5 font-display text-h2 font-semibold text-abyss">
          What the model is — and{' '}
          <span className="font-serif font-normal italic text-teal-ink">isn’t.</span>
        </h1>
        <p className="mt-6 max-w-xl text-lead text-ink-soft">
          Project specifications reflect the training design. The deployed checkpoint, evaluation metrics and service contract still need verification.
        </p>
      </header>

      <div className="mt-14 grid gap-14 lg:grid-cols-12">
        <section data-reveal aria-labelledby="facts" className="lg:col-span-6">
          <h2 id="facts" className="font-display text-h3 font-semibold text-abyss">
            Specification
          </h2>
          <dl className="mt-6">
            {modelFacts.map((fact) => (
              <div key={fact.label} className="grid grid-cols-[minmax(0,1fr)_minmax(0,1.3fr)] gap-4 border-t border-abyss/15 py-3.5 text-[0.9375rem]">
                <dt className="text-ink-soft">{fact.label}</dt>
                <dd className={fact.value ? 'font-medium text-abyss' : 'text-ink-soft italic'}>
                  {fact.value ?? 'Not available'}
                </dd>
              </div>
            ))}
          </dl>
        </section>

        <section data-reveal aria-labelledby="reading" className="lg:col-span-5 lg:col-start-8">
          <h2 id="reading" className="font-display text-h3 font-semibold text-abyss">
            Reading a result
          </h2>
          <div className="mt-6 space-y-5 text-[0.9375rem] leading-relaxed text-ink-soft">
            <p>
              <strong className="font-semibold text-abyss">Predicted class.</strong> One of two labels the model was
              trained to separate. It is the model’s best match, not a finding.
            </p>
            <p>
              <strong className="font-semibold text-abyss">Confidence.</strong> The model’s output score. A high value
              does not mean the model is correct.
            </p>
            <p>
              <strong className="font-semibold text-abyss">Grad-CAM.</strong> A coarse map of regions associated with
              the prediction. It is not an outline of disease.
            </p>
          </div>
        </section>
      </div>

      <section aria-labelledby="limits" className="mt-20">
        <h2 id="limits" data-reveal className="font-display text-h3 font-semibold text-abyss">
          Limitations
        </h2>
        <ol className="mt-6 grid gap-x-12 md:grid-cols-2">
          {limitations.map((item, index) => (
            <li key={item.title} data-reveal className="grid grid-cols-[2.5rem_1fr] gap-3 border-t border-abyss/15 py-6">
              <span className="font-serif text-3xl italic leading-none text-teal-muted">{index + 1}</span>
              <div>
                <h3 className="font-display text-lg font-semibold tracking-tight text-abyss">{item.title}</h3>
                <p className="mt-1.5 text-[0.9375rem] leading-relaxed text-ink-soft">{item.body}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>

      <div data-reveal className="mt-14">
        <ButtonLink to="/app/analyze" size="lg" arrow>
          Begin analysis
        </ButtonLink>
      </div>
    </div>
  )
}
