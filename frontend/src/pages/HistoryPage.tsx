import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowUpRight, History as HistoryIcon, SearchX, Search } from 'lucide-react'
import { PageHeader } from '@/components/layout/PageHeader'
import { ButtonLink } from '@/components/ui/Button'
import { EmptyState } from '@/components/ui/EmptyState'
import { useAnalyses } from '@/features/analysis/analysis-context'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { formatConfidence, formatDateTime } from '@/lib/format'

export default function HistoryPage() {
  useDocumentTitle('Session history')
  const { analyses } = useAnalyses()
  const [query, setQuery] = useState('')
  const [label, setLabel] = useState('all')

  const labels = useMemo(() => Array.from(new Set(analyses.map((item) => item.result.label))), [analyses])

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase()
    return analyses.filter(
      (item) =>
        (label === 'all' || item.result.label === label) && (!needle || item.fileName.toLowerCase().includes(needle)),
    )
  }, [analyses, query, label])

  const clearFilters = () => {
    setQuery('')
    setLabel('all')
  }

  return (
    <div className="space-y-8">
      <PageHeader
        title="Session history"
        description="Analyses from this session. The frontend holds images and results in browser memory; reloading clears this list."
        action={
          <ButtonLink to="/app/analyze" arrow>
            Begin new analysis
          </ButtonLink>
        }
      />

      {analyses.length === 0 ? (
        <EmptyState
          icon={HistoryIcon}
          title="No analyses yet"
          description="Completed analyses appear here, with their predicted class and a link back to the full result."
          action={
            <ButtonLink to="/app/analyze" variant="secondary" arrow>
              Upload an image
            </ButtonLink>
          }
        />
      ) : (
        <>
          <form role="search" onSubmit={(event) => event.preventDefault()} className="grid gap-4 sm:grid-cols-[minmax(0,1fr)_14rem]">
            <div>
              <label htmlFor="history-search" className="mb-2 block text-sm font-medium text-abyss">
                Search by file name
              </label>
              <div className="relative">
                <Search aria-hidden="true" className="pointer-events-none absolute left-4 top-1/2 size-4 -translate-y-1/2 text-ink-soft" />
                <input
                  id="history-search"
                  type="search"
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  className="h-12 w-full rounded-sm border border-abyss/30 bg-white pl-11 pr-4 text-base hover:border-abyss/60"
                />
              </div>
            </div>
            <div>
              <label htmlFor="history-class" className="mb-2 block text-sm font-medium text-abyss">
                Predicted class
              </label>
              <select
                id="history-class"
                value={label}
                onChange={(event) => setLabel(event.target.value)}
                className="h-12 w-full rounded-sm border border-abyss/30 bg-white px-3 text-base hover:border-abyss/60"
              >
                <option value="all">All classes</option>
                {labels.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>
          </form>

          <p role="status" aria-live="polite" className="text-[0.8125rem] text-ink-soft">
            Showing {filtered.length} of {analyses.length} {analyses.length === 1 ? 'analysis' : 'analyses'}
          </p>

          {filtered.length === 0 ? (
            <EmptyState
              icon={SearchX}
              title="No analyses match"
              description="Try a different file name, or clear the filters."
              action={
                <button type="button" onClick={clearFilters} className="inline-flex min-h-11 items-center text-sm font-medium text-teal-ink underline decoration-sand underline-offset-4">
                  Clear filters
                </button>
              }
            />
          ) : (
            <>
              <table className="hidden w-full text-left text-[0.9375rem] md:table">
                <caption className="sr-only">Analyses completed in this session</caption>
                <thead>
                  <tr className="border-b border-abyss/25 text-eyebrow uppercase tracking-[0.12em] text-teal-ink">
                    <th scope="col" className="py-3 pr-4 font-medium">Image</th>
                    <th scope="col" className="py-3 pr-4 font-medium">File</th>
                    <th scope="col" className="py-3 pr-4 font-medium">Date</th>
                    <th scope="col" className="py-3 pr-4 font-medium">Predicted class</th>
                    <th scope="col" className="py-3 pr-4 font-medium">Confidence</th>
                    <th scope="col" className="py-3 pr-4 font-medium">Grad-CAM</th>
                    <th scope="col" className="py-3 font-medium"><span className="sr-only">Open</span></th>
                  </tr>
                </thead>
                <tbody>
                  {filtered.map((item) => (
                    <tr key={item.id} className="border-b border-abyss/12">
                      <td className="py-3 pr-4">
                        <img src={item.imageUrl} alt="" className="size-12 bg-abyss object-cover" />
                      </td>
                      <td className="max-w-[14rem] truncate py-3 pr-4 font-medium text-abyss">{item.fileName}</td>
                      <td className="py-3 pr-4 text-ink-soft">{formatDateTime(item.createdAt)}</td>
                      <td className="py-3 pr-4 text-abyss">{item.result.label}</td>
                      <td className="py-3 pr-4 tabular-nums text-abyss">{formatConfidence(item.result.confidence)}</td>
                      <td className="py-3 pr-4 text-ink-soft">{item.result.gradcamUrl ? 'Yes' : 'No'}</td>
                      <td className="py-3 text-right">
                        <Link
                          to={`/app/analysis/${item.id}`}
                          className="inline-flex min-h-11 items-center gap-1 text-sm font-medium text-teal-ink underline decoration-sand underline-offset-4"
                        >
                          Open<span className="sr-only"> {item.fileName}</span>
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              <ul className="md:hidden">
                {filtered.map((item) => (
                  <li key={item.id} className="border-b border-abyss/12 first:border-t">
                    <Link to={`/app/analysis/${item.id}`} className="grid grid-cols-[3.5rem_1fr_auto] items-center gap-4 py-4">
                      <img src={item.imageUrl} alt="" className="size-14 bg-abyss object-cover" />
                      <span className="min-w-0">
                        <span className="block truncate font-medium text-abyss">{item.fileName}</span>
                        <span className="block text-[0.8125rem] text-ink-soft">
                          {item.result.label} · {formatConfidence(item.result.confidence)}
                        </span>
                        <span className="block text-[0.8125rem] text-ink-soft">{formatDateTime(item.createdAt)}</span>
                      </span>
                      <ArrowUpRight aria-hidden="true" className="size-5 text-ink-soft" />
                    </Link>
                  </li>
                ))}
              </ul>
            </>
          )}
        </>
      )}
    </div>
  )
}
