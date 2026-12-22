import {
  useId,
  useRef,
  useState,
  type ReactNode,
} from 'react'

import { Link, useParams } from 'react-router-dom'

import {
  ArrowLeft,
  FileQuestion,
  ImageOff,
  RotateCcw,
  ZoomIn,
  ZoomOut,
  Layers3,
  Info,
} from 'lucide-react'

import { PageHeader } from '@/components/layout/PageHeader'
import { ButtonLink } from '@/components/ui/Button'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { EmptyState } from '@/components/ui/EmptyState'
import { CompareSlider } from '@/components/xray/CompareSlider'

import { useRestoredAnalysis } from '@/hooks/useRestoredAnalysis'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { cn } from '@/lib/cn'


type Mode = 'compare' | 'overlay'

const MIN_ZOOM = 1
const MAX_ZOOM = 4
const ZOOM_STEP = 0.5
const DEFAULT_OPACITY = 40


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
      className="grid size-11 place-items-center rounded-md border border-abyss/25 text-abyss transition-colors hover:border-abyss hover:bg-abyss/5 disabled:pointer-events-none disabled:opacity-40"
    >
      {children}
    </button>
  )
}


export default function GradcamPage() {

  useDocumentTitle('Grad-CAM viewer')

  const { analysisId = '' } = useParams()
  const {
    analysis,
    loading,
    error,
  } = useRestoredAnalysis(analysisId)

  const scrollRef = useRef<HTMLDivElement>(null)
  const opacityId = useId()

  const [mode, setMode] = useState<Mode>('compare')
  const [position, setPosition] = useState(50)
  const [opacity, setOpacity] = useState(DEFAULT_OPACITY)
  const [zoom, setZoom] = useState(1)


  // Back navigation

  const back = (
    <Link
      to={
        analysis
          ? `/app/analysis/${analysis.id}`
          : '/app/history'
      }
      className="inline-flex min-h-11 items-center gap-2 text-sm font-medium text-teal-ink underline decoration-sand underline-offset-4"
    >
      <ArrowLeft
        aria-hidden="true"
        className="size-4"
      />

      {analysis ? 'Back to result' : 'Back to history'}
    </Link>
  )


  // Missing analysis

  if (loading) {
    return (
      <div className="space-y-8">
        <PageHeader title="Grad-CAM viewer" action={back} />

        <div
          role="status"
          className="border border-abyss/15 p-12 text-center"
        >
          <div
            aria-hidden="true"
            className="mx-auto mb-4 size-8 animate-spin rounded-full border-2 border-abyss/20 border-t-abyss"
          />

          <p className="font-medium text-abyss">
            Restoring saved visualization...
          </p>

          <p className="mt-2 text-sm text-ink-soft">
            Retrieving the original X-ray and Grad-CAM heatmap.
          </p>
        </div>
      </div>
    )
  }

  if (!analysis) {
    return (
      <div className="space-y-8">

        <PageHeader
          title="Grad-CAM viewer"
          action={back}
        />

        <EmptyState
          icon={FileQuestion}
          title="No prediction available."
          description={error ?? 'This analysis is not available.'}
          action={
            <ButtonLink to="/app/analyze" arrow>
              Start an analysis
            </ButtonLink>
          }
        />

      </div>
    )
  }


  // Missing Grad-CAM

  if (!analysis.result.gradcamUrl) {
    return (
      <div className="space-y-8">

        <PageHeader
          title="Grad-CAM viewer"
          action={back}
        />

        <EmptyState
          icon={ImageOff}
          title="No Grad-CAM image was returned"
          description="The model response for this analysis did not include a heatmap, so there is nothing to compare or overlay."
          action={
            <ButtonLink
              to="/app/analyze"
              variant="secondary"
              arrow
            >
              Start another analysis
            </ButtonLink>
          }
        />

      </div>
    )
  }


  // Actual backend images

  const { result } = analysis

  const overlayUrl =
    result.overlayUrl ?? result.gradcamUrl

  const rawHeatmapUrl = result.heatmapUrl

  const hasRawHeatmap = Boolean(rawHeatmapUrl)

  const original = (
    <img
      src={analysis.imageUrl}
      alt="Original uploaded image"
      className="size-full object-contain"
      draggable={false}
    />
  )

  const comparisonImage = (
    <img
      src={overlayUrl ?? ''}
      alt="Grad-CAM overlay returned by the model"
      className="size-full object-contain"
      draggable={false}
    />
  )

  const heatmap = (
    <img
      src={rawHeatmapUrl ?? overlayUrl ?? ''}
      alt="Grad-CAM visualization"
      className="size-full object-contain"
      draggable={false}
    />
  )


  // Zoom and reset

  const updateZoom = (value: number) => {
    const nextZoom = Math.min(
      MAX_ZOOM,
      Math.max(MIN_ZOOM, value),
    )

    setZoom(nextZoom)

    if (nextZoom === MIN_ZOOM) {
      scrollRef.current?.scrollTo({
        left: 0,
        top: 0,
      })
    }
  }

  const reset = () => {
    setZoom(MIN_ZOOM)
    setPosition(50)
    setOpacity(DEFAULT_OPACITY)
    setMode('compare')

    scrollRef.current?.scrollTo({
      left: 0,
      top: 0,
    })
  }

  const changed =
    zoom !== MIN_ZOOM ||
    position !== 50 ||
    opacity !== DEFAULT_OPACITY ||
    mode !== 'compare'


  return (
    <div className="space-y-8">

      {/* Page header */}

      <PageHeader
        title="Grad-CAM viewer"
        description={analysis.fileName}
        action={back}
      />


      {/* Main viewer layout */}

      <div className="grid items-stretch gap-5 lg:grid-cols-12">


        {/* Image viewer */}

        <section
          aria-labelledby="viewer-title"
          className="workspace-panel flex min-w-0 flex-col overflow-hidden lg:col-span-8"
        >

          {/* Viewer header */}

          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-abyss/12 px-4 py-3">

            <h2
              id="viewer-title"
              className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink"
            >
              Image explanation
            </h2>

            <div className="flex items-center gap-2 text-xs text-ink-soft">

              <span>
                {mode === 'compare'
                  ? 'Comparison view'
                  : 'Overlay view'}
              </span>

              <span className="rounded-md border border-abyss/12 px-2 py-1 font-medium tabular-nums text-abyss">
                {zoom}×
              </span>

            </div>

          </div>


          {/* Image canvas */}

          <div className="flex flex-1 flex-col justify-center bg-abyss">

            <div
              ref={scrollRef}
              data-surface="dark"
              className={cn(
                'relative w-full imaging-surface',
                zoom > 1
                  ? 'overflow-auto'
                  : 'overflow-hidden',
              )}
              style={{
                height: 'clamp(280px, 48vh, 560px)',
              }}
            >

              <div
                className="relative"
                style={{
                  width: `${zoom * 100}%`,
                  height: `${zoom * 100}%`,
                }}
              >

                {mode === 'compare' ? (

                  <CompareSlider
                    className="size-full"
                    label="Compare the original image with the Grad-CAM overlay"
                    beforeLabel="Original"
                    afterLabel="Grad-CAM"
                    value={position}
                    onValueChange={setPosition}
                    before={original}
                    after={comparisonImage}
                  />

                ) : (

                  <div className="relative size-full">

                    <div className="absolute inset-0">
                      {original}
                    </div>

                    <div
                      className="absolute inset-0"
                      style={{
                        opacity: opacity / 100,
                      }}
                    >
                      {heatmap}
                    </div>

                    <span className="pointer-events-none absolute left-3 top-3 bg-abyss/85 px-2.5 py-1 text-[0.6875rem] font-medium uppercase tracking-[0.12em] text-porcelain">
                      Overlay · {opacity}%
                    </span>

                  </div>

                )}

              </div>

            </div>

          </div>


          {/* Viewer footer */}

          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-abyss/12 px-4 py-3">

            <p className="text-xs leading-5 text-ink-soft">

              {zoom > 1
                ? 'Scroll inside the viewer to pan.'
                : mode === 'compare'
                  ? 'Drag the divider or use the arrow keys to compare.'
                  : 'Adjust opacity to explore the heatmap.'}

            </p>

            <span className="text-xs font-medium text-teal-ink">

              {zoom === 1
                ? 'Fit to viewer'
                : `Zoom ${zoom}×`}

            </span>

          </div>

        </section>


        {/* Viewer controls */}

        <aside
          aria-label="Viewer controls"
          className="workspace-panel flex min-w-0 flex-col p-5 lg:col-span-4"
        >

          <h2 className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink">
            View controls
          </h2>


          {/* View mode */}

          <fieldset className="mt-5">

            <legend className="text-xs font-medium text-ink-soft">
              Display mode
            </legend>

            <div className="mt-3 grid grid-cols-2 overflow-hidden rounded-md">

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
                    mode === value
                      ? 'border-abyss bg-abyss text-porcelain'
                      : 'border-abyss/25 text-abyss hover:bg-abyss/5',
                  )}
                >
                  {label}
                </button>

              ))}

            </div>

          </fieldset>


          {/* Opacity slider */}

          <div className="mt-5 border-t border-abyss/12 pt-5">

            <label
              htmlFor={opacityId}
              className="flex items-center justify-between gap-2 text-sm font-medium text-abyss"
            >

              <span>Overlay opacity</span>

              <span className="tabular-nums text-ink-soft">
                {opacity}%
              </span>

            </label>

            <input
              id={opacityId}
              type="range"
              min={0}
              max={100}
              value={opacity}
              disabled={mode !== 'overlay'}
              onChange={(event) =>
                setOpacity(Number(event.target.value))
              }
              className="mt-2 h-9 w-full accent-teal-ink disabled:opacity-40"
              aria-describedby={`${opacityId}-note`}
            />

            <p
              id={`${opacityId}-note`}
              className="text-xs leading-5 text-ink-soft"
            >

              {mode !== 'overlay'
                ? 'Available in Overlay view.'
                : hasRawHeatmap
                  ? 'Adjust heatmap opacity over the original.'
                  : 'Adjust the returned overlay visibility.'}

            </p>

          </div>


          {/* Zoom controls */}

          <div className="mt-5 border-t border-abyss/12 pt-5">

            <div className="flex items-center justify-between">

              <p className="text-xs font-medium text-ink-soft">
                Zoom level
              </p>

              <span className="text-sm font-semibold tabular-nums text-abyss">
                {zoom}×
              </span>

            </div>

            <div className="mt-3 flex gap-2">

              <ToolButton
                label="Zoom out"
                disabled={zoom <= MIN_ZOOM}
                onClick={() =>
                  updateZoom(zoom - ZOOM_STEP)
                }
              >
                <ZoomOut
                  aria-hidden="true"
                  className="size-5"
                />
              </ToolButton>

              <ToolButton
                label="Zoom in"
                disabled={zoom >= MAX_ZOOM}
                onClick={() =>
                  updateZoom(zoom + ZOOM_STEP)
                }
              >
                <ZoomIn
                  aria-hidden="true"
                  className="size-5"
                />
              </ToolButton>

              <ToolButton
                label="Reset view"
                disabled={!changed}
                onClick={reset}
              >
                <RotateCcw
                  aria-hidden="true"
                  className="size-5"
                />
              </ToolButton>

            </div>

            <p className="mt-3 text-xs text-ink-soft">
              Zoom from 1× to 4×.
            </p>

          </div>


          {/* Explanation status */}

          <div className="mt-auto pt-5">

            <div className="flex items-center gap-3 rounded-md border border-abyss/12 bg-abyss/[0.025] p-3">

              <Layers3
                aria-hidden="true"
                className="size-5 shrink-0 text-teal-ink"
              />

              <div>

                <p className="text-sm font-medium text-abyss">
                  Explanation available
                </p>

                <p className="mt-1 text-xs text-ink-soft">
                  Target class: {result.targetClass ?? result.label}
                </p>

              </div>

            </div>

          </div>

        </aside>

      </div>


      {/* Heatmap interpretation */}

      <section
        aria-labelledby="interpretation-title"
        className="workspace-panel overflow-hidden"
      >

        <div className="flex items-center gap-2 border-b border-abyss/12 px-5 py-4">

          <Info
            aria-hidden="true"
            className="size-4 text-teal-ink"
          />

          <h2
            id="interpretation-title"
            className="font-display text-lg font-semibold tracking-tight text-abyss"
          >
            Understanding the heatmap
          </h2>

        </div>


        <div className="space-y-5 p-5">


          {/* Heatmap colour legend */}

          <div>

            <p className="mb-3 text-xs font-medium text-ink-soft">
              Relative model activation
            </p>

            <div
              role="img"
              aria-label="Heatmap colour scale from blue, lower relative activation, to red, higher relative activation"
              className="h-2.5 w-full rounded-full"
              style={{
                background:
                  'linear-gradient(to right, #000080, #0000ff, #00ffff, #80ff80, #ffff00, #ff0000, #800000)',
              }}
            />

            <div className="mt-2 flex justify-between text-xs text-ink-soft">

              <span>Lower activation</span>

              <span>Higher activation</span>

            </div>

          </div>


          {/* Interpretation details */}

          <div className="grid gap-5 border-t border-abyss/12 pt-5 md:grid-cols-3">

            <div>

              <h3 className="text-sm font-semibold text-abyss">
                Model attention
              </h3>

              <p className="mt-2 text-sm leading-6 text-ink-soft">
                Highlighted regions are associated with the model’s prediction.
              </p>

            </div>


            <div>

              <h3 className="text-sm font-semibold text-abyss">
                Relative activation
              </h3>

              <p className="mt-2 text-sm leading-6 text-ink-soft">
                Warmer colours indicate stronger relative activation within this explanation, not disease severity.
              </p>

            </div>


            <div>

              <h3 className="text-sm font-semibold text-abyss">
                Important limitations
              </h3>

              <p className="mt-2 text-sm leading-6 text-ink-soft">
                The map is coarse. Highlighting does not establish disease location, and absence of highlighting does not establish normal anatomy.
              </p>

            </div>

          </div>

        </div>

      </section>


      {/* Educational disclaimer */}

      <Disclaimer />

    </div>
  )
}
