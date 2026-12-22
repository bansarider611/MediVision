import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  FileQuestion,
  Maximize2,
  CheckCircle2,
  Cpu,
  Clock3,
  ScanLine,
  Layers3,
} from 'lucide-react'

import { PageHeader } from '@/components/layout/PageHeader'
import { ButtonLink } from '@/components/ui/Button'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { EmptyState } from '@/components/ui/EmptyState'
import { CompareSlider } from '@/components/xray/CompareSlider'

import { useRestoredAnalysis } from '@/hooks/useRestoredAnalysis'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { limitations } from '@/features/landing/data/content'

import {
  formatConfidence,
  formatDateTime,
  formatProcessingTime,
} from '@/lib/format'

import { formatFileSize } from '@/lib/validation'


export default function AnalysisResultPage() {
  useDocumentTitle('Analysis result')

  const { analysisId = '' } = useParams()
  const {
    analysis,
    loading,
    error,
  } = useRestoredAnalysis(analysisId)

  const [position, setPosition] = useState(50)

  if (loading) {
    return (
      <div className="space-y-8">
        <PageHeader title="Analysis result" />

        <div
          role="status"
          className="border border-abyss/15 p-12 text-center"
        >
          <div
            aria-hidden="true"
            className="mx-auto mb-4 size-8 animate-spin rounded-full border-2 border-abyss/20 border-t-abyss"
          />

          <p className="font-medium text-abyss">
            Restoring saved analysis...
          </p>

          <p className="mt-2 text-sm text-ink-soft">
            Retrieving your X-ray and AI results.
          </p>
        </div>
      </div>
    )
  }

  if (!analysis) {
    return (
      <div className="space-y-8">
        <PageHeader title="Analysis result" />

        <EmptyState
          icon={FileQuestion}
          title="No prediction available."
          description={error ?? 'This analysis is not available.'}
          action={
            <div className="flex flex-wrap gap-3">
              <ButtonLink to="/app/analyze" arrow>
                Start an analysis
              </ButtonLink>

              <ButtonLink
                to="/app/history"
                variant="secondary"
              >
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

  const confidencePercent =
    result.confidence === null
      ? null
      : result.confidence * 100

  const probabilities = result.probabilities

  const processingTime =
    result.processingTimeMs !== undefined
      ? formatProcessingTime(result.processingTimeMs)
      : 'Not provided'

  const analysisDetails = [
    {
      icon: Cpu,
      label: 'Model architecture',
      value: 'DenseNet121',
    },
    {
      icon: ScanLine,
      label: 'Model input',
      value: '224 × 224 px',
    },
    {
      icon: Clock3,
      label: 'Processing time',
      value: processingTime,
    },
    {
      icon: Layers3,
      label: 'Explainability',
      value: hasGradcam
        ? 'Grad-CAM available'
        : 'Not available',
    },
  ]


  return (
    <div className="space-y-8">

      {/* Page header */}

      <PageHeader
        title="Analysis result"
        description={`${analysis.fileName} · ${formatFileSize(analysis.fileSize)} · ${formatDateTime(analysis.createdAt)}`}
        action={
          <ButtonLink to="/app/analyze" arrow>
            Start another analysis
          </ButtonLink>
        }
      />


      {/* Main analysis workspace */}

      <div className="grid items-stretch gap-5 lg:grid-cols-12">


        {/* X-ray viewer */}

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
              Image analysis
            </h2>

            <div className="flex items-center gap-2 text-xs text-teal-ink">
              <CheckCircle2
                className="size-3.5"
                aria-hidden="true"
              />
              Analysis completed
            </div>

          </div>


          {/* Image comparison */}

          <div className="flex flex-1 flex-col justify-center bg-abyss">

            {hasGradcam ? (

              <CompareSlider
                className="aspect-[4/3] w-full"
                label="Compare the original image with the Grad-CAM overlay"
                beforeLabel="Original"
                afterLabel="Grad-CAM"
                value={position}
                onValueChange={setPosition}

                before={
                  <img
                    src={analysis.imageUrl}
                    alt="Original uploaded image"
                    className="size-full object-contain"
                    draggable={false}
                  />
                }

                after={
                  <img
                    src={result.gradcamUrl ?? ''}
                    alt="Grad-CAM overlay returned by the model"
                    className="size-full object-contain"
                    draggable={false}
                  />
                }
              />

            ) : (

              <div
                data-surface="dark"
                className="relative aspect-[4/3] overflow-hidden imaging-surface"
              >

                <img
                  src={analysis.imageUrl}
                  alt="Original uploaded image"
                  className="absolute inset-0 size-full object-contain"
                />

                <span className="absolute left-3 top-3 bg-abyss/85 px-2.5 py-1 text-[0.6875rem] font-medium uppercase tracking-[0.12em] text-porcelain">
                  Original
                </span>

              </div>

            )}

          </div>


          {/* Viewer footer */}

          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-abyss/12 px-4 py-3">

            <p className="text-xs leading-5 text-ink-soft">
              {hasGradcam
                ? 'Drag the divider to compare images.'
                : 'No Grad-CAM visualization is available.'}
            </p>

            {hasGradcam && (

              <Link
                to={`/app/analysis/${analysis.id}/gradcam`}
                className="inline-flex items-center gap-2 text-xs font-medium text-teal-ink underline decoration-sand underline-offset-4"
              >

                <Maximize2
                  aria-hidden="true"
                  className="size-3.5"
                />

                Detailed viewer

              </Link>

            )}

          </div>

        </section>


        {/* Model output panel */}

        <section
          aria-labelledby="result-title"
          className="workspace-panel flex min-w-0 flex-col p-5 lg:col-span-4"
        >

          <h2
            id="result-title"
            className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink"
          >
            Model output
          </h2>


          <dl className="mt-4 flex-1 divide-y divide-abyss/12 border-t border-abyss/12">


            {/* Prediction */}

            <div className="py-4">

              <dt className="text-xs text-ink-soft">
                Predicted class
              </dt>

              <dd className="mt-2 font-display text-3xl font-semibold tracking-tight text-abyss">
                {result.label}
              </dd>

            </div>


            {/* Confidence */}

            <div className="py-4">

              <dt className="text-xs text-ink-soft">
                Model confidence
              </dt>

              <dd className="mt-2">

                <span className="font-display text-3xl font-semibold tracking-tight text-abyss">
                  {formatConfidence(result.confidence)}
                </span>

                {confidencePercent !== null && (

                  <div
                    role="meter"
                    aria-label="Model confidence"
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-valuenow={confidencePercent}
                    className="mt-3 h-1.5 overflow-hidden rounded-full bg-abyss/12"
                  >

                    <div
                      className="h-full rounded-full bg-teal-ink transition-all duration-700"
                      style={{
                        width: `${confidencePercent}%`,
                      }}
                    />

                  </div>

                )}

                <p className="mt-3 text-xs leading-5 text-ink-soft">
                  Model output score, not clinical certainty.
                </p>

              </dd>

            </div>


            {/* Class probabilities */}

            <div className="py-4">

              <dt className="text-xs text-ink-soft">
                Class probabilities
              </dt>

              <dd className="mt-4 space-y-4">

                {probabilities ? (

                  (['NORMAL', 'PNEUMONIA'] as const).map(
                    (className) => {

                      const probability =
                        probabilities[className]

                      const percentage =
                        probability * 100

                      const label =
                        className === 'NORMAL'
                          ? 'Normal'
                          : 'Pneumonia'

                      return (

                        <div key={className}>

                          <div className="flex items-center justify-between gap-2 text-sm">

                            <span className="font-medium text-abyss">
                              {label}
                            </span>

                            <span className="tabular-nums text-abyss">
                              {formatConfidence(probability)}
                            </span>

                          </div>

                          <div
                            role="meter"
                            aria-label={`${label} model probability`}
                            aria-valuemin={0}
                            aria-valuemax={100}
                            aria-valuenow={percentage}
                            className="mt-2 h-1.5 overflow-hidden rounded-full bg-abyss/12"
                          >

                            <div
                              className="h-full rounded-full bg-teal-ink transition-all duration-700"
                              style={{
                                width: `${percentage}%`,
                              }}
                            />

                          </div>

                        </div>

                      )
                    }
                  )

                ) : (

                  <p className="text-sm text-ink-soft">
                    Not provided
                  </p>

                )}

                <p className="text-xs leading-5 text-ink-soft">
                  Model probabilities, not clinical disease risks.
                </p>

              </dd>

            </div>

          </dl>


          {/* Explanation availability */}

          <div className="mt-2 flex items-center gap-3 rounded-md border border-abyss/12 bg-abyss/[0.025] p-3">

            <Layers3
              aria-hidden="true"
              className="size-5 shrink-0 text-teal-ink"
            />

            <div>

              <p className="text-sm font-medium text-abyss">
                {hasGradcam
                  ? 'Explanation available'
                  : 'Explanation unavailable'}
              </p>

              <p className="mt-1 text-xs text-ink-soft">
                {hasGradcam
                  ? 'Grad-CAM visualization'
                  : 'No heatmap returned'}
              </p>

            </div>

          </div>

        </section>

      </div>


      {/* Horizontal analysis details */}

      <section
        aria-labelledby="details-title"
        className="workspace-panel overflow-hidden"
      >

        <div className="border-b border-abyss/12 px-5 py-3">

          <h2
            id="details-title"
            className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink"
          >
            Analysis details
          </h2>

        </div>


        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4">

          {analysisDetails.map((detail) => {

            const Icon = detail.icon

            return (

              <div
                key={detail.label}
                className="flex items-center gap-3 border-b border-abyss/12 px-5 py-5 xl:border-b-0 xl:border-r xl:last:border-r-0"
              >

                <div className="flex size-10 shrink-0 items-center justify-center rounded-md bg-abyss/[0.04]">

                  <Icon
                    aria-hidden="true"
                    className="size-5 text-teal-ink"
                  />

                </div>


                <div className="min-w-0">

                  <p className="text-xs text-ink-soft">
                    {detail.label}
                  </p>

                  <p className="mt-1 text-sm font-semibold text-abyss">
                    {detail.value}
                  </p>

                </div>

              </div>

            )
          })}

        </div>

      </section>


      {/* Limitations and educational disclaimer */}

      <section
        aria-labelledby="limits-title"
        className="border-t border-abyss/12 pt-6"
      >

        <h2
          id="limits-title"
          className="font-display text-xl font-semibold tracking-tight text-abyss"
        >
          Read this result with care
        </h2>


        <ul className="mt-4 grid gap-x-10 gap-y-3 text-[0.875rem] leading-6 text-ink-soft md:grid-cols-2">

          {[
            limitations[0],
            limitations[3],
            limitations[4],
            limitations[5],
          ].map((item) => (

            <li key={item.title}>

              <strong className="font-semibold text-abyss">
                {item.title}.
              </strong>{' '}

              {item.body}

            </li>

          ))}

        </ul>


        <Disclaimer className="mt-5" />

      </section>

    </div>
  )
}
