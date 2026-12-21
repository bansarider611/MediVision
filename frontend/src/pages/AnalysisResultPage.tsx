import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { FileQuestion, Maximize2 } from 'lucide-react'
import { PageHeader } from '@/components/layout/PageHeader'
import { ButtonLink } from '@/components/ui/Button'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { EmptyState } from '@/components/ui/EmptyState'
import { CompareSlider } from '@/components/xray/CompareSlider'
import { useAnalyses } from '@/features/analysis/analysis-context'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { limitations } from '@/features/landing/data/content'
import { formatConfidence, formatDateTime } from '@/lib/format'
import { formatFileSize } from '@/lib/validation'

export default function AnalysisResultPage() {
  useDocumentTitle('Analysis result')
  const { analysisId = '' } = useParams()
  const { getAnalysis } = useAnalyses()
  const analysis = getAnalysis(analysisId)
  const [position, setPosition] = useState(50)

  if (!analysis) {
    return (
      <div className="space-y-8">
        <PageHeader title="Analysis result" />
        <EmptyState
          icon={FileQuestion}
          title="No prediction available."
          description="This analysis isn’t in the current session. Frontend results are held in browser memory only and are cleared when the page is reloaded."
          action={
            <div className="flex flex-wrap gap-3">
              <ButtonLink to="/app/analyze" arrow>
                Start an analysis
              </ButtonLink>
              <ButtonLink to="/app/history" variant="secondary">
                View history
              </ButtonLink>
            </div>
          }
        />
      </div>
    )
  }

  const { result } = analysis
  const hasGradcam = Boolean(result.gradcamUrl)
  const confidencePercent = result.confidence === null ? null : Math.round(result.confidence * 1000) / 10

  return (
    <div className="space-y-10">
      <PageHeader
        title="Analysis result"
        description={`${analysis.fileName} · ${formatFileSize(analysis.fileSize)} · ${formatDateTime(analysis.createdAt)}`}
        action={
          <ButtonLink to="/app/analyze" arrow>
            Start another analysis
          </ButtonLink>
        }
      />

      <div className="grid gap-10 lg:grid-cols-12">
        <section aria-labelledby="viewer-title" className="lg:col-span-8">
          <h2 id="viewer-title" className="sr-only">
            Image viewer
          </h2>
          {hasGradcam ? (
            <CompareSlider
              className="aspect-[4/3] w-full rounded-md"
              label="Compare the original image with the Grad-CAM heatmap"
              beforeLabel="Original"
              afterLabel="Grad-CAM"
              value={position}
              onValueChange={setPosition}
              before={<img src={analysis.imageUrl} alt="Original uploaded image" className="size-full object-contain" draggable={false} />}
              after={<img src={result.gradcamUrl ?? ''} alt="Grad-CAM heatmap returned by the model" className="size-full object-contain" draggable={false} />}
            />
          ) : (
            <div data-surface="dark" className="relative aspect-[4/3] overflow-hidden imaging-surface">
              <img src={analysis.imageUrl} alt="Uploaded image" className="absolute inset-0 size-full object-contain" />
              <span className="absolute left-3 top-3 bg-abyss/85 px-2.5 py-1 text-[0.6875rem] font-medium uppercase tracking-[0.12em] text-porcelain">
                Original
              </span>
            </div>
          )}
          <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
            <p className="text-[0.8125rem] text-ink-soft">
              {hasGradcam
                ? 'Drag the divider, or focus it and use the arrow keys.'
                : 'No Grad-CAM image was returned for this analysis.'}
            </p>
            {hasGradcam && (
              <Link
                to={`/app/analysis/${analysis.id}/gradcam`}
                className="inline-flex min-h-11 items-center gap-2 text-sm font-medium text-teal-ink underline decoration-sand underline-offset-4"
              >
                <Maximize2 aria-hidden="true" className="size-4" />
                Open detailed viewer
              </Link>
            )}
          </div>
        </section>

        <section aria-labelledby="result-title" className="workspace-panel min-w-0 p-5 lg:col-span-4">
          <h2 id="result-title" className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink">
            Model output
          </h2>
          <dl className="mt-4 divide-y divide-abyss/12 border-y border-abyss/12">
            <div className="py-5">
              <dt className="text-[0.8125rem] text-ink-soft">Predicted class</dt>
              <dd className="mt-1 font-display text-3xl font-semibold tracking-tight text-abyss">{result.label}</dd>
            </div>
            <div className="py-5">
              <dt className="text-[0.8125rem] text-ink-soft">Model confidence</dt>
              <dd className="mt-1 font-display text-3xl font-semibold tracking-tight text-abyss">
                {formatConfidence(result.confidence)}
              </dd>
              {confidencePercent !== null && (
                <div
                  role="meter"
                  aria-label="Model confidence"
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-valuenow={confidencePercent}
                  className="mt-3 h-1.5 w-full bg-abyss/12"
                >
                  <div className="h-full bg-teal-ink" style={{ width: `${confidencePercent}%` }} />
                </div>
              )}
              <p className="mt-3 text-[0.8125rem] leading-5 text-ink-soft">
                The model’s output score — not clinical certainty.
              </p>
            </div>
            <div className="py-5">
              <dt className="text-[0.8125rem] text-ink-soft">Grad-CAM</dt>
              <dd className="mt-1 font-medium text-abyss">{hasGradcam ? 'Returned by the model' : 'Not returned'}</dd>
            </div>
          </dl>
        </section>
      </div>

      <section aria-labelledby="limits-title" className="border-t border-abyss/12 pt-8">
        <h2 id="limits-title" className="font-display text-xl font-semibold tracking-tight text-abyss">
          Read this result with care
        </h2>
        <ul className="mt-4 grid gap-x-10 gap-y-3 text-[0.9375rem] text-ink-soft md:grid-cols-2">
          {[limitations[0], limitations[3], limitations[4], limitations[5]].map((item) => (
            <li key={item.title}>
              <strong className="font-semibold text-abyss">{item.title}.</strong> {item.body}
            </li>
          ))}
        </ul>
        <Disclaimer className="mt-6" />
      </section>
    </div>
  )
}
