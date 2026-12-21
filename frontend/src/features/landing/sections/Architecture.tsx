import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { Eyebrow } from '@/components/ui/Eyebrow'
import { MaskLines } from '@/components/motion/MaskLines'
import { cn } from '@/lib/cn'
import { pipeline } from '../data/content'

function Connector({ vertical, running }: { vertical?: boolean; running: boolean }) {
  return (
    <svg
      aria-hidden="true"
      focusable="false"
      className={cn('shrink-0 text-sand', vertical ? 'mx-auto h-8 w-3 xl:hidden' : 'hidden h-3 w-8 xl:block')}
      viewBox={vertical ? '0 0 12 32' : '0 0 32 12'}
      fill="none"
    >
      <line
        x1={vertical ? 6 : 0}
        y1={vertical ? 0 : 6}
        x2={vertical ? 6 : 32}
        y2={vertical ? 32 : 6}
        stroke="currentColor"
        strokeWidth="1.25"
        strokeDasharray="4 6"
        className={running ? "flow-dash" : undefined}
      />
    </svg>
  )
}

export function Architecture() {
  const [active, setActive] = useState('cnn')
  const rail = useRef<HTMLOListElement>(null)
  const [inView, setInView] = useState(false)
  useEffect(() => {
    const target = rail.current
    if (!target) return
    const observer = new IntersectionObserver(([entry]) => setInView(entry.isIntersecting), { threshold: .12 })
    observer.observe(target)
    return () => observer.disconnect()
  }, [])
  const selected = pipeline.find((node) => node.id === active) ?? pipeline[0]

  return (
    <section
      id="architecture"
      aria-labelledby="arch-title"
      data-surface="dark"
      className="texture-grain relative overflow-hidden bg-abyss py-16 text-porcelain lg:py-24"
    >
      <span aria-hidden="true" className="grid-lines pointer-events-none absolute inset-0 opacity-70" />
      <div className="shell relative">
        <div data-reveal>
          <Eyebrow tone="dark">Architecture</Eyebrow>
        </div>
        <MaskLines
          onScroll
          className="mt-5 max-w-3xl font-display text-h2 font-semibold"
          lines={[
            <span id="arch-title" key="a">
              From pixels to a
            </span>,
            <span key="b">
              <span className="font-serif font-normal italic text-sand">legible</span> answer.
            </span>,
          ]}
        />
        <p data-reveal className="mt-6 max-w-xl text-lead text-sage">
          Six stages across two environments. Select a stage to see what it does — and what is still undocumented.
        </p>

        <div data-reveal className="mt-14">
          <div className="hidden gap-4 text-eyebrow font-medium uppercase tracking-[0.14em] text-sand xl:grid xl:grid-cols-[1fr_4fr_1fr]">
            <span className="border-t border-sand/60 pt-3">Browser · React</span>
            <span className="border-t border-sand/60 pt-3">Server · FastAPI + PyTorch</span>
            <span className="border-t border-sand/60 pt-3 text-right">Browser · React</span>
          </div>

          <ol ref={rail} className="mt-6 flex flex-col items-stretch xl:flex-row xl:items-stretch">
            {pipeline.map((node, index) => {
              const isActive = node.id === active
              return (
                <li key={node.id} className="flex flex-col xl:flex-1 xl:flex-row xl:items-center">
                  <button
                    type="button"
                    aria-pressed={isActive}
                    onClick={() => setActive(node.id)}
                    className={cn(
                      'flex min-h-28 w-full flex-1 flex-col justify-between border p-4 text-left transition-colors duration-300',
                      isActive
                        ? 'border-sand bg-porcelain text-abyss'
                        : 'border-porcelain/25 text-porcelain hover:border-porcelain/70',
                    )}
                  >
                    <span className={cn('text-[0.6875rem] font-medium tracking-[0.14em]', isActive ? 'text-teal-ink' : 'text-sand')}>
                      {String(index + 1).padStart(2, '0')} · {node.zone === 'client' ? 'CLIENT' : 'SERVER'}
                    </span>
                    <span className="mt-4 font-display text-[1.0625rem] font-semibold leading-tight tracking-tight">
                      {node.title}
                    </span>
                  </button>
                  {index < pipeline.length - 1 && (
                    <>
                      <Connector key={active + "-h"} running={inView} />
                      <Connector key={active + "-v"} vertical running={inView} />
                    </>
                  )}
                </li>
              )
            })}
          </ol>

          <div aria-live="polite" key={active} className="architecture-detail mt-8 grid gap-6 border-t border-porcelain/15 pt-8 lg:min-h-24 lg:grid-cols-12">
            <p className="text-eyebrow font-medium uppercase tracking-[0.14em] text-sand lg:col-span-4">{selected.tech}</p>
            <p className="max-w-2xl text-[1.0625rem] leading-relaxed text-sage lg:col-span-8">{selected.body}</p>
          </div>
        </div>

        <p data-reveal className="mt-10 max-w-2xl text-[0.8125rem] leading-6 text-sage/90">
          No accuracy, precision, recall or latency figures are shown. Verified model information appears on the{' '}
          <Link to="/model" className="underline decoration-sand underline-offset-4">
            model page
          </Link>{' '}
          only once it exists.
        </p>
      </div>
    </section>
  )
}
