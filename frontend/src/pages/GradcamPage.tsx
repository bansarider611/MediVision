import { useId, useRef, useState, type ReactNode } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, FileQuestion, ImageOff, RotateCcw, ZoomIn, ZoomOut } from 'lucide-react'
import { PageHeader } from '@/components/layout/PageHeader'
import { ButtonLink } from '@/components/ui/Button'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { EmptyState } from '@/components/ui/EmptyState'
import { CompareSlider } from '@/components/xray/CompareSlider'
import { useAnalyses } from '@/features/analysis/analysis-context'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { cn } from '@/lib/cn'

type Mode = 'compare' | 'overlay'
const MIN_ZOOM = 1
const MAX_ZOOM = 4
const ZOOM_STEP = 0.5

function ToolButton({
  label,
  onClick,
  disabled,
  children,
}: {
  label: string
  onClick: () => void
  disabled?: boolean
  children: ReactNode
}) {
  return (
    <button
      type="button"
      title={label}
      aria-label={label}
      onClick={onClick}
      disabled={disabled}
      className="grid size-11 place-items-center border border-abyss/35 text-abyss transition-colors hover:border-abyss disabled:pointer-events-none disabled:opacity-40"
    >
      {children}
    </button>
  )
}

export default function GradcamPage() {
  useDocumentTitle('Grad-CAM viewer')
  const { analysisId = '' } = useParams()
  const { getAnalysis } = useAnalyses()
  const analysis = getAnalysis(analysisId)

  const scrollRef = useRef<HTMLDivElement>(null)
  const opacityId = useId()
  const [mode, setMode] = useState<Mode>('compare')
  const [position, setPosition] = useState(50)
  const [opacity, setOpacity] = useState(70)
  const [zoom, setZoom] = useState(1)

  const back = (
    <Link
      to={analysis ? `/app/analysis/${analysis.id}` : '/app/history'}
      className="inline-flex min-h-11 items-center gap-2 text-sm font-medium text-teal-ink underline decoration-sand underline-offset-4"
    >
      <ArrowLeft aria-hidden="true" className="size-4" />
      {analysis ? 'Back to result' : 'Back to history'}
    </Link>
  )

  if (!analysis) {
    return (
      <div className="space-y-8">
        <PageHeader title="Grad-CAM viewer" action={back} />
        <EmptyState
          icon={FileQuestion}
          title="No prediction available."
          description="This analysis isn’t in the current session. Frontend results are held in browser memory only and are cleared on reload."
          action={
            <ButtonLink to="/app/analyze" arrow>
              Start an analysis
            </ButtonLink>
          }
        />
      </div>
    )
  }

  if (!analysis.result.gradcamUrl) {
    return (
      <div className="space-y-8">
        <PageHeader title="Grad-CAM viewer" action={back} />
        <EmptyState
          icon={ImageOff}
          title="No Grad-CAM image was returned"
          description="The model response for this analysis did not include a heatmap, so there is nothing to compare or overlay."
          action={
            <ButtonLink to="/app/analyze" variant="secondary" arrow>
              Start another analysis
            </ButtonLink>
          }
        />
      </div>
    )
  }

  const heatmapUrl = analysis.result.gradcamUrl
  const original = (
    <img src={analysis.imageUrl} alt="Original uploaded image" className="size-full object-contain" draggable={false} />
  )
  const heatmap = (
    <img src={heatmapUrl} alt="Grad-CAM heatmap returned by the model" className="size-full object-contain" draggable={false} />
  )

  const reset = () => {
    setZoom(1)
    setPosition(50)
    setOpacity(70)
    scrollRef.current?.scrollTo({ left: 0, top: 0 })
  }
  const changed = zoom !== 1 || position !== 50 || opacity !== 70

  return (
    <div className="space-y-8">
      <PageHeader title="Grad-CAM viewer" description={analysis.fileName} action={back} />

      <div className="grid gap-8 lg:grid-cols-12">
        <div className="lg:col-span-8">
          <div ref={scrollRef} data-surface="dark" className="max-h-[72svh] overflow-auto rounded-md imaging-surface">
            <div style={{ width: `${zoom * 100}%` }} className="aspect-[4/3]">
              {mode === 'compare' ? (
                <CompareSlider
                  className="size-full"
                  label="Compare the original image with the Grad-CAM heatmap"
                  beforeLabel="Original"
                  afterLabel="Grad-CAM"
                  value={position}
                  onValueChange={setPosition}
                  before={original}
                  after={heatmap}
                />
              ) : (
                <div className="relative size-full">
                  <div className="absolute inset-0">{original}</div>
                  <div className="absolute inset-0" style={{ opacity: opacity / 100 }}>
                    {heatmap}
                  </div>
                  <span className="pointer-events-none absolute left-3 top-3 bg-abyss/85 px-2.5 py-1 text-[0.6875rem] font-medium uppercase tracking-[0.12em] text-porcelain">
                    Overlay · {opacity}%
                  </span>
                </div>
              )}
            </div>
          </div>
          <p className="mt-3 text-[0.8125rem] text-ink-soft">
            {zoom > 1 ? 'Scroll inside the viewer to pan while zoomed.' : 'Zoom in to inspect detail, then scroll to pan.'}
          </p>
        </div>

        <aside className="workspace-panel min-w-0 space-y-7 p-5 lg:col-span-4" aria-label="Viewer controls">
          <fieldset>
            <legend className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink">View</legend>
            <div className="mt-3 grid grid-cols-2">
              {(
                [
                  ['compare', 'Compare'],
                  ['overlay', 'Overlay'],
                ] as const
              ).map(([value, label]) => (
                <button
                  key={value}
                  type="button"
                  aria-pressed={mode === value}
                  onClick={() => setMode(value)}
                  className={cn(
                    'h-11 border text-sm font-medium transition-colors first:border-r-0',
                    mode === value ? 'border-abyss bg-abyss text-porcelain' : 'border-abyss/35 text-abyss hover:border-abyss',
                  )}
                >
                  {label}
                </button>
              ))}
            </div>
          </fieldset>

          <div>
            <label htmlFor={opacityId} className="flex justify-between text-sm font-medium text-abyss">
              <span>Overlay opacity</span>
              <span className="tabular-nums text-ink-soft">{opacity}%</span>
            </label>
            <input
              id={opacityId}
              type="range"
              min={0}
              max={100}
              value={opacity}
              disabled={mode !== 'overlay'}
              onChange={(event) => setOpacity(Number(event.target.value))}
              className="mt-3 h-11 w-full accent-teal-ink disabled:opacity-40"
              aria-describedby={`${opacityId}-note`}
            />
            <p id={`${opacityId}-note`} className="text-[0.8125rem] text-ink-soft">
              {mode === 'overlay' ? 'Fade the heatmap over the original.' : 'Available in Overlay view.'}
            </p>
          </div>

          <div>
            <p className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink">Zoom · {zoom}×</p>
            <div className="mt-3 flex gap-2">
              <ToolButton label="Zoom out" disabled={zoom <= MIN_ZOOM} onClick={() => setZoom((z) => Math.max(MIN_ZOOM, z - ZOOM_STEP))}>
                <ZoomOut aria-hidden="true" className="size-5" />
              </ToolButton>
              <ToolButton label="Zoom in" disabled={zoom >= MAX_ZOOM} onClick={() => setZoom((z) => Math.min(MAX_ZOOM, z + ZOOM_STEP))}>
                <ZoomIn aria-hidden="true" className="size-5" />
              </ToolButton>
              <ToolButton label="Reset view" disabled={!changed} onClick={reset}>
                <RotateCcw aria-hidden="true" className="size-5" />
              </ToolButton>
            </div>
          </div>

          <div className="border-t border-abyss/12 pt-6">
            <h2 className="font-display text-lg font-semibold tracking-tight text-abyss">Interpreting the heatmap</h2>
            <ul className="mt-3 space-y-2 text-[0.875rem] leading-relaxed text-ink-soft">
              <li>Highlighted regions are associated with the model’s prediction.</li>
              <li>Highlighting is not a finding, and absence of highlighting is not a clear result.</li>
              <li>The map is coarse. Do not read it as an outline of anatomy or disease.</li>
            </ul>
            <Disclaimer className="mt-5" />
          </div>
        </aside>
      </div>
    </div>
  )
}
