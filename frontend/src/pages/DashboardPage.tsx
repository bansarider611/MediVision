import { Link } from 'react-router-dom'
import { ArrowUpRight, ImageOff, ScanLine, Layers3, BookOpen } from 'lucide-react'
import { PageHeader } from '@/components/layout/PageHeader'
import { ButtonLink } from '@/components/ui/Button'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { EmptyState } from '@/components/ui/EmptyState'
import { StatusChip } from '@/components/ui/StatusChip'
import { useAnalyses } from '@/features/analysis/analysis-context'
import { modelFacts } from '@/features/model-info/modelFacts'
import { useBackendStatus } from '@/hooks/useBackendStatus'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { formatConfidence, formatDateTime } from '@/lib/format'

export default function DashboardPage() {
  useDocumentTitle('Dashboard')
  const { analyses } = useAnalyses()
  const { status } = useBackendStatus()
  const withGradcam = analyses.filter((item) => item.result.gradcamUrl).length
  const recent = analyses.slice(0, 5)

  const overview = [
    { label: 'Analyses this session', value: String(analyses.length) },
    { label: 'With Grad-CAM', value: String(withGradcam) },
  ]

  return (
    <div className="space-y-7 dashboard-entrance">
      <PageHeader
        title="Workspace overview"
        description="Explore the analysis workflow. This dashboard reflects only your current browser session."
        action={
          <ButtonLink to="/app/analyze" size="md" arrow>
            Begin new analysis
          </ButtonLink>
        }
      />

      <section className="rose-panel relative isolate overflow-hidden rounded-md p-6 sm:p-8" data-surface="dark">
        <img src="/images/medivision-anatomy-small.webp" alt="" className="pointer-events-none absolute inset-y-0 right-0 hidden h-full w-2/5 object-cover opacity-55 xl:block" />
        <span className="absolute bottom-3 right-3 hidden rounded-sm bg-abyss/85 px-2 py-1 text-xs text-white xl:block">Illustrative artwork</span>
        <div className="relative max-w-md">
          <h2 className="font-display text-[clamp(1.5rem,3vw,2.25rem)] font-semibold leading-tight">Your next <span className="font-serif font-normal italic text-vanilla">insight.</span></h2>
          <p className="mt-3 text-sm leading-relaxed text-white">Start with a de-identified sample radiograph, then inspect the model's response when the analysis service is available.</p>
          <ButtonLink to="/app/analyze" variant="light" className="mt-5 !text-abyss" arrow>Upload a sample</ButtonLink>
        </div>
      </section>
      <section aria-labelledby="overview-title">
        <h2 id="overview-title" className="sr-only">
          Analysis overview
        </h2>
        <dl className="grid gap-3 sm:grid-cols-3">
          {overview.map((item) => (
            <div key={item.label} className="workspace-panel p-5">
              <dt className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink">{item.label}</dt>
              <dd className="mt-3 font-display text-4xl font-semibold tracking-tight text-abyss">{item.value}</dd>
            </div>
          ))}
          <div className="workspace-panel p-5">
            <dt className="text-eyebrow font-medium uppercase tracking-[0.14em] text-teal-ink">Analysis service</dt>
            <dd className="mt-3">
              <StatusChip status={status} className="text-base" />
            </dd>
          </div>
        </dl>
      </section>

      <div className="grid gap-5 lg:grid-cols-12">
        <section aria-labelledby="recent-title" className="min-w-0 lg:col-span-7">
          <div className="flex items-end justify-between">
            <h2 id="recent-title" className="font-display text-xl font-semibold tracking-tight text-abyss">
              Recent analyses
            </h2>
            {recent.length > 0 && (
              <Link to="/app/history" className="inline-flex min-h-11 items-center text-sm font-medium text-teal-ink underline decoration-sand underline-offset-4">
                View all
              </Link>
            )}
          </div>
          {recent.length === 0 ? (
            <EmptyState
              icon={ImageOff}
              title="No analyses yet"
              description="Completed analyses will appear here. No predictions are generated until the analysis service returns them."
              action={
                <ButtonLink to="/app/analyze" variant="secondary" arrow>
                  Upload an image
                </ButtonLink>
              }
            />
          ) : (
            <ul className="mt-4 border-t border-abyss/12">
              {recent.map((item) => (
                <li key={item.id} className="border-b border-abyss/12">
                  <Link
                    to={`/app/analysis/${item.id}`}
                    className="group grid grid-cols-[3.5rem_1fr_auto] items-center gap-4 py-4"
                  >
                    <img src={item.imageUrl} alt="" className="size-14 bg-abyss object-cover" />
                    <span className="min-w-0">
                      <span className="block truncate font-medium text-abyss">{item.fileName}</span>
                      <span className="block text-[0.8125rem] text-ink-soft">
                        {formatDateTime(item.createdAt)} · {item.result.label} · {formatConfidence(item.result.confidence)}
                      </span>
                    </span>
                    <ArrowUpRight aria-hidden="true" className="size-5 text-ink-soft transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section aria-labelledby="model-title" className="workspace-panel min-w-0 p-5 lg:col-span-5">
          <h2 id="model-title" className="font-display text-xl font-semibold tracking-tight text-abyss">
            Model information
          </h2>
          <dl className="mt-4">
            {modelFacts.slice(0, 6).map((fact) => (
              <div key={fact.label} className="grid grid-cols-2 gap-4 border-t border-abyss/12 py-3 text-[0.9375rem]">
                <dt className="text-ink-soft">{fact.label}</dt>
                <dd className="font-medium text-abyss">{fact.value ?? 'Not available'}</dd>
              </div>
            ))}
          </dl>
          <Link to="/model" className="mt-3 inline-flex min-h-11 items-center text-sm font-medium text-teal-ink underline decoration-sand underline-offset-4">
            Full specification & limitations
          </Link>
        </section>
      </div>

      <section aria-label="Explore MediVision" className="grid gap-3 sm:grid-cols-3">
        {[{ icon: ScanLine, to: '/app/analyze', title: 'New analysis', description: 'Preview and submit a sample' },
          { icon: Layers3, to: '/#explainability', title: 'Grad-CAM demo', description: 'Explore an illustrative comparison' },
          { icon: BookOpen, to: '/model', title: 'Model information', description: 'Understand the scope and limits' }].map(({ icon: Icon, to, title, description }) =>
            <Link key={to} to={to} className="workspace-panel group p-4 transition-colors hover:border-rose-taupe">
              <div className="flex items-center justify-between gap-2"><Icon aria-hidden="true" className="size-5 text-teal-ink" /><ArrowUpRight aria-hidden="true" className="size-4 text-teal-ink" /></div>
              <h2 className="mt-3 font-display font-semibold text-abyss">{title}</h2><p className="mt-1 text-xs text-ink-soft">{description}</p>
            </Link>
          )}
      </section>
      <Disclaimer className="border-t border-abyss/12 pt-6" />
    </div>
  )
}
