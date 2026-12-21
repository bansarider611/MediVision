import { useRef, useState, type KeyboardEvent } from 'react'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { gsap, useGSAP, NO_PREFERENCE_MOTION } from '@/lib/gsap'
import { Eyebrow } from '@/components/ui/Eyebrow'
import { MaskLines } from '@/components/motion/MaskLines'
import { cn } from '@/lib/cn'
import { workflowSteps } from '../data/content'

/** Small, honest schematic for each step. No medical imagery, no results. */
function StepVisual({ id }: { id: string }) {
  const line = 'stroke-sage'
  switch (id) {
    case 'upload':
      return (
        <svg viewBox="0 0 320 220" className="h-full w-full" aria-hidden="true" focusable="false" fill="none">
          <rect x="40" y="30" width="240" height="160" className={line} strokeOpacity="0.5" strokeDasharray="6 6" />
          <path d="M160 140V84m0 0-22 22m22-22 22 22" stroke="#ebccaa" strokeWidth="2" strokeLinecap="square" />
          <text x="160" y="172" textAnchor="middle" fill="#f7e6a9" fontSize="12" fontFamily="Inter Variable, sans-serif">
            PNG · JPG · JPEG · up to 5 MB
          </text>
        </svg>
      )
    case 'inference':
      return (
        <svg viewBox="0 0 320 220" className="h-full w-full" aria-hidden="true" focusable="false" fill="none">
          {[0, 1, 2, 3].map((i) => (
            <g key={i}>
              <rect x={40 + i * 62} y={110 - (28 + (i % 2) * 22)} width="40" height={(28 + (i % 2) * 22) * 2} className={line} strokeOpacity="0.6" />
              {i < 3 && <line x1={80 + i * 62} y1="110" x2={102 + i * 62} y2="110" stroke="#ebccaa" />}
            </g>
          ))}
          <text x="160" y="196" textAnchor="middle" fill="#f7e6a9" fontSize="12" fontFamily="Inter Variable, sans-serif">
            Normal · Pneumonia
          </text>
        </svg>
      )
    case 'gradcam':
      return (
        <svg viewBox="0 0 320 220" className="h-full w-full" aria-hidden="true" focusable="false" fill="none">
          <defs>
            <radialGradient id="hiw-heat">
              <stop offset="0" stopColor="#b5664a" stopOpacity="0.9" />
              <stop offset="1" stopColor="#b5664a" stopOpacity="0" />
            </radialGradient>
          </defs>
          <circle cx="160" cy="105" r="80" className={line} strokeOpacity="0.3" />
          <circle cx="160" cy="105" r="46" className={line} strokeOpacity="0.45" />
          <circle cx="188" cy="90" r="44" fill="url(#hiw-heat)" />
          <text x="160" y="205" textAnchor="middle" fill="#f7e6a9" fontSize="12" fontFamily="Inter Variable, sans-serif">
            Illustrative attention map
          </text>
        </svg>
      )
    default:
      return (
        <svg viewBox="0 0 320 220" className="h-full w-full" aria-hidden="true" focusable="false" fill="none">
          {['Predicted class', 'Model confidence', 'Grad-CAM'].map((label, i) => (
            <g key={label}>
              <line x1="48" y1={70 + i * 46} x2="272" y2={70 + i * 46} className={line} strokeOpacity="0.3" />
              <text x="48" y={62 + i * 46} fill="#f7e6a9" fontSize="12" fontFamily="Inter Variable, sans-serif">
                {label}
              </text>
              <text x="272" y={62 + i * 46} textAnchor="end" fill="#ebccaa" fontSize="12" fontFamily="Inter Variable, sans-serif">
                from the API
              </text>
            </g>
          ))}
        </svg>
      )
  }
}

export function HowItWorks() {
  const root = useRef<HTMLElement>(null)
  const [active, setActive] = useState(0)
  const reduce = useReducedMotion()
  const tabRefs = useRef<(HTMLButtonElement | null)[]>([])

  useGSAP(
    () => {
      const mm = gsap.matchMedia()
      mm.add(NO_PREFERENCE_MOTION, () => {
        gsap.from('[data-rail-track]', {
          scaleY: 0,
          transformOrigin: 'top center',
          duration: 1.4,
          ease: 'expo.out',
          scrollTrigger: { trigger: '[data-rail-track]', start: 'top 80%', once: true },
        })
      })
      return () => mm.revert()
    },
    { scope: root },
  )

  const onKeyDown = (event: KeyboardEvent<HTMLButtonElement>, index: number) => {
    let next = index
    if (event.key === 'ArrowDown' || event.key === 'ArrowRight') next = (index + 1) % workflowSteps.length
    else if (event.key === 'ArrowUp' || event.key === 'ArrowLeft')
      next = (index - 1 + workflowSteps.length) % workflowSteps.length
    else if (event.key === 'Home') next = 0
    else if (event.key === 'End') next = workflowSteps.length - 1
    else return
    event.preventDefault()
    setActive(next)
    tabRefs.current[next]?.focus()
  }

  const step = workflowSteps[active]
  const progress = active / (workflowSteps.length - 1)

  return (
    <section ref={root} id="how-it-works" aria-labelledby="how-title" className="bg-white py-16 lg:py-24">
      <div className="shell">
        <div data-reveal>
          <Eyebrow>The process</Eyebrow>
        </div>
        <MaskLines
          onScroll
          className="mt-5 max-w-3xl font-display text-h2 font-semibold text-abyss"
          lines={[
            <span id="how-title" key="a">
              Four steps,
            </span>,
            <span key="b">
              <span className="font-serif font-normal italic text-teal-ink">a clearer</span> view.
            </span>,
          ]}
        />

        <div className="mt-9 grid gap-8 lg:mt-12 lg:grid-cols-12 lg:gap-14">
          <div className="relative lg:col-span-5">
            <div aria-hidden="true" data-rail-track className="absolute bottom-6 left-[1.4rem] top-6 w-px bg-abyss/15">
              <div
                className="h-full w-full origin-top bg-sand transition-transform duration-700 ease-out-expo motion-reduce:transition-none"
                style={{ transform: `scaleY(${progress})` }}
              />
            </div>
            <div role="tablist" aria-label="MediVision workflow" aria-orientation="vertical" className="relative space-y-2">
              {workflowSteps.map((item, index) => {
                const selected = index === active
                const Icon = item.icon
                return (
                  <button
                    key={item.id}
                    ref={(el) => {
                      tabRefs.current[index] = el
                    }}
                    role="tab"
                    type="button"
                    id={`step-tab-${item.id}`}
                    aria-selected={selected}
                    aria-controls="step-panel"
                    tabIndex={selected ? 0 : -1}
                    onClick={() => setActive(index)}
                    onKeyDown={(event) => onKeyDown(event, index)}
                    className="group grid w-full grid-cols-[2.8rem_1fr] items-start gap-4 py-3 text-left"
                  >
                    <span
                      className={cn(
                        'relative z-10 grid size-11 place-items-center border transition-colors duration-300',
                        selected ? 'border-abyss bg-abyss text-porcelain' : 'border-abyss/25 bg-white text-abyss group-hover:border-abyss',
                      )}
                    >
                      <Icon aria-hidden="true" className="size-5" strokeWidth={1.5} />
                    </span>
                    <span>
                      <span className="block text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink">
                        {item.number}
                      </span>
                      <span className="mt-1 block font-display text-xl font-semibold tracking-tight text-abyss">
                        {item.title}
                      </span>
                      <span className="mt-1 block text-[0.9375rem] text-ink-soft">{item.summary}</span>
                    </span>
                  </button>
                )
              })}
            </div>
          </div>

          <div
            id="step-panel"
            role="tabpanel"
            aria-labelledby={`step-tab-${step.id}`}
            tabIndex={0}
            data-surface="dark"
            className="texture-grain relative min-h-[20rem] overflow-hidden bg-abyss p-6 text-porcelain sm:p-8 lg:col-span-7"
          >
            <span aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0" />
            <AnimatePresence mode="wait">
              <motion.div
                key={step.id}
                className="relative flex h-full min-h-[18rem] flex-col"
                initial={{ opacity: reduce ? 1 : 0.3, y: reduce ? 0 : 18 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: reduce ? 1 : 0.3, y: reduce ? 0 : -12 }}
                transition={{ duration: reduce ? 0 : 0.35, ease: [0.16, 1, 0.3, 1] }}
              >
                <div className="flex items-center justify-between text-[0.6875rem] font-medium uppercase tracking-[0.18em] text-sand">
                  <span>Step {step.number}</span>
                  <span>Schematic</span>
                </div>
                <div className="my-4 flex-1">
                  <div className="mx-auto h-40 max-w-sm sm:h-48">
                    <StepVisual id={step.id} />
                  </div>
                </div>
                <p className="max-w-lg text-[0.9375rem] leading-relaxed text-sage">{step.detail}</p>
              </motion.div>
            </AnimatePresence>
          </div>
        </div>
      </div>
    </section>
  )
}
