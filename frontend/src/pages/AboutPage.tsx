import { useRef } from 'react'
import { Eyebrow } from '@/components/ui/Eyebrow'
import { ButtonLink } from '@/components/ui/Button'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { useScrollReveal } from '@/hooks/useScrollReveal'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { workflowSteps } from '@/features/landing/data/content'

const stack = [
  { name: 'PyTorch', role: 'CNN classifier for Normal vs Pneumonia' },
  { name: 'Grad-CAM', role: 'Gradient-based visual explanation' },
  { name: 'FastAPI', role: 'Serves the model over HTTP' },
  { name: 'React + TypeScript', role: 'This interface' },
  { name: 'GSAP + Motion', role: 'Scroll, text and interface motion' },
  { name: 'Tailwind CSS', role: 'Design tokens and layout' },
]

export default function AboutPage() {
  useDocumentTitle('About the platform')
  const root = useRef<HTMLDivElement>(null)
  useScrollReveal(root)

  return (
    <div ref={root} className="shell py-16 lg:py-24">
      <header className="grid gap-8 lg:grid-cols-12">
        <div className="lg:col-span-8">
          <Eyebrow>About the platform</Eyebrow>
          <h1 className="mt-5 font-display text-h2 font-semibold text-abyss">
            A project about{' '}
            <span className="font-serif font-normal italic text-teal-ink">legible</span> models.
          </h1>
        </div>
        <p className="max-w-md text-lead text-ink-soft lg:col-span-4 lg:self-end">
          MediVision is an educational chest X-ray classifier paired with Grad-CAM, built to explore how a model’s
          output and its attention can be presented honestly.
        </p>
      </header>

      <div className="mt-16 grid gap-14 border-t border-abyss/15 pt-12 lg:grid-cols-12">
        <section data-reveal aria-labelledby="purpose" className="lg:col-span-4">
          <h2 id="purpose" className="font-display text-h3 font-semibold text-abyss">
            Purpose & scope
          </h2>
          <p className="mt-4 text-[0.9375rem] leading-relaxed text-ink-soft">
            The goal is learning: how a CNN classifies an image, and how a visual explanation can sit beside the
            prediction. It is an AI/ML engineering portfolio piece, not a clinical product.
          </p>
          <Disclaimer className="mt-6" />
        </section>

        <section data-reveal aria-labelledby="workflow" className="lg:col-span-8">
          <h2 id="workflow" className="font-display text-h3 font-semibold text-abyss">
            Workflow
          </h2>
          <ol className="mt-6">
            {workflowSteps.map((step) => (
              <li key={step.id} className="grid grid-cols-[3rem_1fr] gap-4 border-t border-abyss/15 py-5">
                <span className="font-serif text-2xl italic text-teal-muted">{step.number}</span>
                <div>
                  <h3 className="font-display text-lg font-semibold tracking-tight text-abyss">{step.title}</h3>
                  <p className="mt-1.5 max-w-xl text-[0.9375rem] leading-relaxed text-ink-soft">{step.detail}</p>
                </div>
              </li>
            ))}
          </ol>
        </section>

        <section data-reveal aria-labelledby="tech" className="lg:col-span-12">
          <h2 id="tech" className="font-display text-h3 font-semibold text-abyss">
            Technology
          </h2>
          <dl className="mt-6 grid gap-x-10 sm:grid-cols-2 lg:grid-cols-3">
            {stack.map((item) => (
              <div key={item.name} className="border-t border-abyss/15 py-5">
                <dt className="font-display text-base font-semibold text-abyss">{item.name}</dt>
                <dd className="mt-1 text-[0.9375rem] text-ink-soft">{item.role}</dd>
              </div>
            ))}
          </dl>
          <p className="mt-4 max-w-xl text-[0.8125rem] text-ink-soft">
            The model and backend are developed separately from this frontend.
          </p>
        </section>
      </div>

      <div data-reveal className="mt-16 flex flex-col gap-3 sm:flex-row">
        <ButtonLink to="/app/analyze" size="lg" arrow>
          Begin analysis
        </ButtonLink>
        <ButtonLink to="/model" variant="secondary" size="lg">
          Model & limitations
        </ButtonLink>
      </div>
    </div>
  )
}
