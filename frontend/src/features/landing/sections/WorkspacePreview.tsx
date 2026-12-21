import { useRef } from 'react'
import { FileImage, History, LayoutDashboard, ScanLine, Upload } from 'lucide-react'
import { gsap, useGSAP, NO_PREFERENCE_MOTION } from '@/lib/gsap'
import { Eyebrow } from '@/components/ui/Eyebrow'
import { MaskLines } from '@/components/motion/MaskLines'
import { ButtonLink } from '@/components/ui/Button'
import { LogoMark } from '@/components/brand/Logo'

/** Static rendering of the real workspace layout in its empty, pre-analysis state. */
function InterfaceMock() {
  return (
    <div
      role="img"
      aria-label="Preview of the MediVision workspace: sidebar, an empty upload area, and a result panel reading No prediction available."
      className="overflow-hidden border border-abyss/20 bg-porcelain shadow-[0_40px_80px_-40px_rgba(25,43,53,0.5)]"
    >
      <div className="flex h-9 items-center gap-1.5 border-b border-abyss/15 bg-white px-4" aria-hidden="true">
        <span className="size-2 rounded-full bg-abyss/20" />
        <span className="size-2 rounded-full bg-abyss/20" />
        <span className="size-2 rounded-full bg-abyss/20" />
        <span className="ml-4 text-[0.6875rem] text-ink-soft">medivision / app / analyze</span>
      </div>
      <div className="grid min-h-[18rem] grid-cols-[3.25rem_1fr] sm:grid-cols-[10rem_1fr]" aria-hidden="true">
        <div className="flex flex-col gap-1 bg-abyss p-2.5 text-porcelain sm:p-4">
          <LogoMark tone="light" className="mb-4 size-6" />
          {[
            { icon: LayoutDashboard, label: 'Dashboard' },
            { icon: Upload, label: 'New analysis', active: true },
            { icon: History, label: 'History' },
          ].map(({ icon: Icon, label, active }) => (
            <span
              key={label}
              className={`flex items-center gap-2.5 px-2 py-2 text-[0.75rem] ${active ? 'bg-porcelain/12 text-porcelain' : 'text-sage'}`}
            >
              <Icon className="size-4 shrink-0" />
              <span className="hidden sm:inline">{label}</span>
            </span>
          ))}
        </div>
        <div className="p-4 sm:p-6">
          <p className="font-display text-lg font-semibold tracking-tight text-abyss">New analysis</p>
          <div className="mt-4 grid gap-4 sm:grid-cols-5">
            <div className="grid min-h-44 place-items-center border border-dashed border-abyss/35 bg-white p-4 text-center sm:col-span-3">
              <div>
                <FileImage className="mx-auto size-7 text-teal-ink" strokeWidth={1.5} />
                <p className="mt-3 text-[0.8125rem] font-medium text-abyss">Drop a chest X-ray here</p>
                <p className="mt-1 text-[0.6875rem] text-ink-soft">PNG, JPG or JPEG · up to 5 MB</p>
              </div>
            </div>
            <div className="flex flex-col justify-between border border-abyss/15 bg-white p-4 sm:col-span-2">
              <p className="text-[0.6875rem] font-medium uppercase tracking-[0.14em] text-teal-ink">Result</p>
              <div>
                <ScanLine className="size-5 text-ink-soft" strokeWidth={1.5} />
                <p className="mt-2 text-[0.8125rem] font-medium text-abyss">No prediction available.</p>
                <p className="mt-1 text-[0.6875rem] leading-4 text-ink-soft">
                  Appears only when the model returns one.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export function WorkspacePreview() {
  const root = useRef<HTMLElement>(null)

  useGSAP(
    () => {
      const mm = gsap.matchMedia()
      mm.add(NO_PREFERENCE_MOTION, () => {
        gsap.fromTo(
          '[data-preview]',
          { yPercent: 5 },
          {
            yPercent: -5,
            ease: 'none',
            scrollTrigger: { trigger: root.current, start: 'top bottom', end: 'bottom top', scrub: true },
          },
        )
      })
      return () => mm.revert()
    },
    { scope: root },
  )

  return (
    <section ref={root} id="workspace" aria-labelledby="workspace-title" className="overflow-hidden bg-vanilla/65 py-16 lg:py-24">
      <div className="shell grid gap-12 lg:grid-cols-12 lg:items-center">
        <div className="lg:col-span-4">
          <div data-reveal>
            <Eyebrow>The workspace</Eyebrow>
          </div>
          <MaskLines
            onScroll
            className="mt-5 font-display text-h2 font-semibold text-abyss"
            lines={[
              <span id="workspace-title" key="a">
                A focused
              </span>,
              <span key="b" className="font-serif font-normal italic text-teal-ink">
                workspace.
              </span>,
            ]}
          />
          <p data-reveal className="mt-6 text-lead text-ink-soft">
            Upload a sample, inspect the original image, and review model outputs when the analysis service is connected.
          </p>
          <p data-reveal className="mt-4 text-[0.8125rem] text-ink-soft">
            Interface preview · no analysis has been run.
          </p>
          <div data-reveal className="mt-8">
            <ButtonLink to="/app/dashboard" variant="secondary" size="md" arrow>
              Open the workspace
            </ButtonLink>
          </div>
        </div>
        <div className="lg:col-span-8 min-w-0">
          <div data-preview>
            <InterfaceMock />
          </div>
        </div>
      </div>
    </section>
  )
}
