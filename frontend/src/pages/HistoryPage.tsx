import {
  useMemo,
  useState,
} from 'react'

import { Link } from 'react-router-dom'

import {
  ArrowUpRight,
  History as HistoryIcon,
  SearchX,
  Search,
  Database,
  ImageOff,
  RefreshCw,
  Trash2,
  ChevronDown,
  AlertCircle,
  Loader2,
} from 'lucide-react'

import { PageHeader } from '@/components/layout/PageHeader'

import { ButtonLink } from '@/components/ui/Button'

import { EmptyState } from '@/components/ui/EmptyState'

import { useAnalyses } from '@/features/analysis/analysis-context'

import { useDocumentTitle } from '@/hooks/useDocumentTitle'

import {
  formatConfidence,
  formatDateTime,
} from '@/lib/format'

import {
  describeApiError,
  storedImageUrl,
} from '@/services/api'

import type {
  AnalysisRecord,
  SavedAnalysis,
  ClassProbabilities,
} from '@/types/analysis'


// ==============================
// Unified History Item
// ==============================

interface HistoryItem {

  id: string

  createdAt: number

  fileName: string

  label: string

  confidence: number | null

  probabilities?: ClassProbabilities

  processingTimeMs?: number

  width: number

  height: number

  heatmapAvailable: boolean

  persisted: boolean

  thumbnailUrl: string | null

  canOpen: boolean
}


// ==============================
// Convert Saved Record
// ==============================

function fromSaved(
  saved: SavedAnalysis,
  session?: AnalysisRecord
): HistoryItem {

  return {

    id: saved.id,

    createdAt: Date.parse(saved.created_at),

    fileName:
      saved.file_name ??
      session?.fileName ??
      'Saved analysis',

    label:
      saved.prediction === 'NORMAL'
        ? 'Normal'
        : 'Pneumonia',

    confidence: saved.confidence,

    probabilities: saved.probabilities,

    processingTimeMs:
      saved.processing_time_ms,

    width: saved.image_width,

    height: saved.image_height,

    heatmapAvailable:
      saved.heatmap_available,

    persisted: true,

    thumbnailUrl:
      session?.imageUrl ??
      (
        saved.images_available
          ? storedImageUrl(saved.id, 'thumbnail')
          : null
      ),

    canOpen: Boolean(session) || saved.images_available,
  }
}


// ==============================
// Convert Session Record
// ==============================

function fromSession(
  session: AnalysisRecord
): HistoryItem {

  return {

    id: session.id,

    createdAt: session.createdAt,

    fileName: session.fileName,

    label: session.result.label,

    confidence:
      session.result.confidence,

    probabilities:
      session.result.probabilities,

    processingTimeMs:
      session.result.processingTimeMs,

    width: session.width,

    height: session.height,

    heatmapAvailable:
      session.result.heatmapAvailable ??
      Boolean(session.result.gradcamUrl),

    persisted:
      Boolean(session.result.analysisId),

    thumbnailUrl: session.imageUrl,

    canOpen: true,
  }
}


function HistoryThumbnail({ src }: { src: string | null }) {

  const [failed, setFailed] = useState(false)

  if (!src || failed) {
    return (
      <div className="flex size-16 items-center justify-center bg-abyss/5">
        <ImageOff className="size-6 text-ink-soft" />
      </div>
    )
  }

  return (
    <img
      src={src}
      alt="Uploaded X-ray"
      loading="lazy"
      onError={() => setFailed(true)}
      className="size-16 bg-abyss object-cover"
    />
  )
}


// ==============================
// History Page
// ==============================

export default function HistoryPage() {

  useDocumentTitle('Analysis history')

  const {

    analyses,

    savedAnalyses,

    historyTotal,

    historyStatus,

    historyError,

    refreshHistory,

    removeAnalysis,

  } = useAnalyses()


  const [query, setQuery] =
    useState('')

  const [label, setLabel] =
    useState('all')

  const [expandedId, setExpandedId] =
    useState<string | null>(null)

  const [confirmDeleteId, setConfirmDeleteId] =
    useState<string | null>(null)

  const [deletingId, setDeletingId] =
    useState<string | null>(null)

  const [deleteError, setDeleteError] =
    useState<string | null>(null)


  // ==============================
  // Merge Saved and Session Records
  // ==============================

  const history = useMemo(() => {

    const records =
      new Map<string, HistoryItem>()

    for (const session of analyses) {

      records.set(
        session.id,
        fromSession(session)
      )
    }

    for (const saved of savedAnalyses) {

      const session = analyses.find(
        (item) => item.id === saved.id
      )

      records.set(
        saved.id,
        fromSaved(saved, session)
      )
    }

    return Array.from(
      records.values()
    ).sort(
      (a, b) => b.createdAt - a.createdAt
    )

  }, [analyses, savedAnalyses])


  // ==============================
  // Search and Filters
  // ==============================

  const labels = useMemo(

    () => Array.from(
      new Set(
        history.map((item) => item.label)
      )
    ),

    [history]
  )


  const filtered = useMemo(() => {

    const needle =
      query.trim().toLowerCase()

    return history.filter((item) => {

      const matchesLabel =
        label === 'all' ||
        item.label === label

      const matchesQuery =
        !needle ||
        item.fileName.toLowerCase().includes(needle) ||
        item.label.toLowerCase().includes(needle) ||
        item.id.toLowerCase().includes(needle)

      return matchesLabel && matchesQuery
    })

  }, [history, query, label])


  const clearFilters = () => {

    setQuery('')

    setLabel('all')
  }


  // ==============================
  // Delete Handler
  // ==============================

  const handleDelete = async (
    id: string
  ) => {

    if (deletingId) {
      return
    }

    setDeletingId(id)

    setDeleteError(null)

    try {

      await removeAnalysis(id)

      setConfirmDeleteId(null)

      setExpandedId((current) =>
        current === id
          ? null
          : current
      )

    } catch (error) {

      setDeleteError(
        describeApiError(error)
      )

    } finally {

      setDeletingId(null)
    }
  }


  // ==============================
  // Page Interface
  // ==============================

  return (

    <div className="space-y-8">

      <PageHeader

        title="Analysis history"

        description="Review previous analyses and reopen saved predictions, original X-rays and Grad-CAM visualizations when images are available."

        action={

          <ButtonLink
            to="/app/analyze"
            arrow
          >
            Begin new analysis
          </ButtonLink>
        }
      />


      {/* History summary */}

      <div className="grid gap-4 sm:grid-cols-3">

        <div className="border border-abyss/15 p-5">

          <Database className="mb-3 size-5 text-teal-ink" />

          <p className="text-sm text-ink-soft">
            Saved analyses
          </p>

          <p className="mt-2 text-3xl font-medium text-abyss">

            {historyStatus === 'disabled'
              ? '—'
              : historyTotal}

          </p>

        </div>

        <div className="border border-abyss/15 p-5">

          <HistoryIcon className="mb-3 size-5 text-teal-ink" />

          <p className="text-sm text-ink-soft">
            Current session
          </p>

          <p className="mt-2 text-3xl font-medium text-abyss">

            {analyses.length}

          </p>

        </div>

        <div className="border border-abyss/15 p-5">

          <p className="mb-3 text-sm font-medium text-teal-ink">
            Storage privacy
          </p>

          <p className="text-sm leading-relaxed text-ink-soft">
            When image storage is enabled, X-rays, file names and Grad-CAM visualizations are saved on the local analysis server. Use de-identified educational dataset images only.
          </p>

        </div>

      </div>


      {/* History connection status */}

      <div className="flex flex-wrap items-center justify-between gap-4 border-y border-abyss/15 py-4">

        <div
          role="status"
          className="flex items-center gap-2 text-sm text-ink-soft"
        >

          {historyStatus === 'loading' && (

            <>

              <Loader2 className="size-4 animate-spin" />

              Loading saved history...

            </>
          )}

          {historyStatus === 'ready' && (

            <>

              <Database className="size-4 text-teal-ink" />

              Database history synchronized

            </>
          )}

          {historyStatus === 'disabled' && (

            <>

              <AlertCircle className="size-4" />

              Persistent history disabled. Session mode active.

            </>
          )}

          {historyStatus === 'error' && (

            <>

              <AlertCircle className="size-4" />

              Unable to synchronize saved history

            </>
          )}

          {historyStatus === 'idle' && (
            'Preparing history...'
          )}

        </div>

        <button

          type="button"

          onClick={() => void refreshHistory()}

          disabled={
            historyStatus === 'loading' ||
            deletingId !== null
          }

          className="inline-flex min-h-11 items-center gap-2 border border-abyss/25 px-4 text-sm font-medium text-abyss transition-colors hover:bg-abyss/5 disabled:opacity-50"

        >

          <RefreshCw

            className={`size-4 ${
              historyStatus === 'loading'
                ? 'animate-spin'
                : ''
            }`}

          />

          Refresh history

        </button>

      </div>


      {/* Error messages */}

      {historyError && (

        <div
          role="alert"
          className="border border-abyss/20 p-4 text-sm text-abyss"
        >

          {historyError}

          {' '}Previously loaded records may be outdated.

        </div>
      )}

      {deleteError && (

        <div
          role="alert"
          className="border border-abyss/20 p-4 text-sm text-abyss"
        >

          {deleteError}

        </div>
      )}


      {/* Empty history */}

      {history.length === 0 ? (

        historyStatus === 'loading' ||
        historyStatus === 'idle' ? (

          <div className="flex items-center justify-center gap-3 py-16 text-sm text-ink-soft">

            <Loader2 className="size-5 animate-spin" />

            Loading analyses...

          </div>

        ) : historyStatus === 'error' ? (

          <EmptyState

            icon={AlertCircle}

            title="History unavailable"

            description="Unable to retrieve saved analyses. Refresh history when the backend is available."

          />

        ) : (

          <EmptyState

            icon={HistoryIcon}

            title="No analyses yet"

            description="Your completed analyses will appear here."

            action={

              <ButtonLink
                to="/app/analyze"
                variant="secondary"
                arrow
              >

                Upload an image

              </ButtonLink>
            }
          />
        )

      ) : (

        <>

          {/* Search and class filter */}

          <form

            role="search"

            onSubmit={(event) =>
              event.preventDefault()
            }

            className="grid gap-4 sm:grid-cols-[minmax(0,1fr)_14rem]"

          >

            <div>

              <label
                htmlFor="history-search"
                className="mb-2 block text-sm font-medium text-abyss"
              >

                Search analyses

              </label>

              <div className="relative">

                <Search className="pointer-events-none absolute left-4 top-1/2 size-4 -translate-y-1/2 text-ink-soft" />

                <input

                  id="history-search"

                  type="search"

                  value={query}

                  placeholder="File name, class or analysis ID"

                  onChange={(event) =>
                    setQuery(event.target.value)
                  }

                  className="h-12 w-full rounded-sm border border-abyss/30 bg-white pl-11 pr-4 text-base hover:border-abyss/60"

                />

              </div>

            </div>

            <div>

              <label

                htmlFor="history-class"

                className="mb-2 block text-sm font-medium text-abyss"

              >

                Predicted class

              </label>

              <select

                id="history-class"

                value={label}

                onChange={(event) =>
                  setLabel(event.target.value)
                }

                className="h-12 w-full rounded-sm border border-abyss/30 bg-white px-3 text-base hover:border-abyss/60"

              >

                <option value="all">
                  All classes
                </option>

                {labels.map((item) => (

                  <option
                    key={item}
                    value={item}
                  >

                    {item}

                  </option>
                ))}

              </select>

            </div>

          </form>


          <p
            role="status"
            className="text-[0.8125rem] text-ink-soft"
          >

            Showing {filtered.length} of {history.length} analyses

          </p>


          {filtered.length === 0 ? (

            <EmptyState

              icon={SearchX}

              title="No analyses match"

              description="Try another search or clear the filters."

              action={

                <button

                  type="button"

                  onClick={clearFilters}

                  className="min-h-11 text-sm font-medium text-teal-ink underline underline-offset-4"

                >

                  Clear filters

                </button>
              }
            />

          ) : (

            <div className="space-y-4">

              {filtered.map((item) => (

                <article

                  key={item.id}

                  className="border border-abyss/15 transition-colors hover:border-abyss/30"

                >

                  <div className="grid items-center gap-5 p-5 sm:grid-cols-[4rem_minmax(0,1fr)_auto]">

                    {/* Image preview */}

                    <HistoryThumbnail
                      key={item.thumbnailUrl ?? item.id}
                      src={item.thumbnailUrl}
                    />


                    {/* Analysis information */}

                    <div className="min-w-0">

                      <div className="flex flex-wrap items-center gap-3">

                        <h3 className="truncate font-medium text-abyss">

                          {item.fileName}

                        </h3>

                        <span className="border border-abyss/20 px-2 py-1 text-xs text-teal-ink">

                          {item.persisted
                            ? 'Saved'
                            : 'Session only'}

                        </span>

                      </div>

                      <p className="mt-2 text-sm text-ink-soft">

                        {formatDateTime(item.createdAt)}

                      </p>

                      <div className="mt-3 flex flex-wrap items-center gap-4 text-sm">

                        <span className="font-medium text-abyss">

                          {item.label}

                        </span>

                        <span className="tabular-nums text-ink-soft">

                          {formatConfidence(item.confidence)} confidence

                        </span>

                      </div>

                    </div>


                    {/* Record actions */}

                    <div className="flex flex-wrap items-center gap-3">

                      {item.canOpen && (

                        <Link

                          to={`/app/analysis/${item.id}`}

                          className="inline-flex min-h-11 items-center gap-1 text-sm font-medium text-teal-ink underline underline-offset-4"

                        >

                          Open

                          <ArrowUpRight className="size-4" />

                        </Link>
                      )}

                      <button

                        type="button"

                        aria-expanded={
                          expandedId === item.id
                        }

                        onClick={() =>

                          setExpandedId((current) =>
                            current === item.id
                              ? null
                              : item.id
                          )
                        }

                        className="inline-flex min-h-11 items-center gap-1 px-2 text-sm text-abyss"

                      >

                        Details

                        <ChevronDown

                          className={`size-4 transition-transform ${
                            expandedId === item.id
                              ? 'rotate-180'
                              : ''
                          }`}

                        />

                      </button>

                      <button

                        type="button"

                        aria-label={`Delete analysis ${item.id}`}

                        disabled={deletingId !== null}

                        onClick={() => {

                          setDeleteError(null)

                          setConfirmDeleteId(item.id)
                        }}

                        className="inline-flex min-h-11 min-w-11 items-center justify-center border border-abyss/20 text-ink-soft hover:bg-abyss/5 disabled:opacity-50"

                      >

                        <Trash2 className="size-4" />

                      </button>

                    </div>

                  </div>


                  {/* Expanded metadata */}

                  {expandedId === item.id && (

                    <div className="space-y-5 border-t border-abyss/15 p-5">

                      <div className="grid gap-4 sm:grid-cols-2">

                        <div>

                          <p className="text-xs text-ink-soft">
                            Predicted class
                          </p>

                          <p className="mt-1 font-medium text-abyss">
                            {item.label}
                          </p>

                        </div>

                        <div>

                          <p className="text-xs text-ink-soft">
                            Processing time
                          </p>

                          <p className="mt-1 font-medium text-abyss">

                            {item.processingTimeMs !== undefined
                              ? `${(item.processingTimeMs / 1000).toFixed(2)} seconds`
                              : 'Unavailable'}

                          </p>

                        </div>

                        <div>

                          <p className="text-xs text-ink-soft">
                            Image dimensions
                          </p>

                          <p className="mt-1 font-medium text-abyss">

                            {item.width} × {item.height}

                          </p>

                        </div>

                        <div>

                          <p className="text-xs text-ink-soft">
                            Grad-CAM generated
                          </p>

                          <p className="mt-1 font-medium text-abyss">

                            {item.heatmapAvailable
                              ? 'Yes'
                              : 'No'}

                          </p>

                        </div>

                      </div>


                      {/* Probability bars */}

                      {item.probabilities && (

                        <div className="space-y-4">

                          {(
                            ['NORMAL', 'PNEUMONIA'] as const
                          ).map((prediction) => (

                            <div key={prediction}>

                              <div className="mb-2 flex justify-between text-sm">

                                <span className="text-abyss">

                                  {prediction === 'NORMAL'
                                    ? 'Normal'
                                    : 'Pneumonia'}

                                </span>

                                <span className="tabular-nums text-ink-soft">

                                  {formatConfidence(
                                    item.probabilities![prediction]
                                  )}

                                </span>

                              </div>

                              <div className="h-2 overflow-hidden bg-abyss/10">

                                <div

                                  className="h-full bg-teal-ink transition-all duration-500"

                                  style={{

                                    width: `${
                                      item.probabilities![prediction] * 100
                                    }%`,
                                  }}

                                />

                              </div>

                            </div>
                          ))}

                        </div>
                      )}


                      <div>

                        <p className="text-xs text-ink-soft">
                          Analysis ID
                        </p>

                        <p className="mt-1 break-all font-mono text-xs text-abyss">

                          {item.id}

                        </p>

                      </div>

                      {!item.canOpen && (

                        <p className="border-l-2 border-abyss/20 pl-3 text-sm leading-relaxed text-ink-soft">

                          Only prediction metadata is retained.
                          The original image and Grad-CAM
                          visualization are no longer available.

                        </p>
                      )}

                    </div>
                  )}


                  {/* Delete confirmation */}

                  {confirmDeleteId === item.id && (

                    <div className="space-y-4 border-t border-abyss/15 p-5">

                      <div>

                        <p className="font-medium text-abyss">

                          Delete this analysis?

                        </p>

                        <p className="mt-1 text-sm text-ink-soft">

                          {item.persisted
                            ? 'This will permanently remove the saved database record, any stored images and its current-session copy.'
                            : 'This will remove the analysis from the current session.'}

                        </p>

                      </div>

                      <div className="flex flex-wrap gap-3">

                        <button

                          type="button"

                          disabled={deletingId !== null}

                          onClick={() =>
                            void handleDelete(item.id)
                          }

                          className="inline-flex min-h-11 items-center gap-2 bg-abyss px-5 text-sm font-medium text-white disabled:opacity-50"

                        >

                          {deletingId === item.id && (

                            <Loader2 className="size-4 animate-spin" />

                          )}

                          {deletingId === item.id
                            ? 'Deleting...'
                            : 'Confirm deletion'}

                        </button>

                        <button

                          type="button"

                          disabled={deletingId !== null}

                          onClick={() =>
                            setConfirmDeleteId(null)
                          }

                          className="min-h-11 border border-abyss/25 px-5 text-sm font-medium text-abyss disabled:opacity-50"

                        >

                          Cancel

                        </button>

                      </div>

                    </div>
                  )}

                </article>
              ))}

            </div>
          )}

        </>
      )}


      {/* Educational disclaimer */}

      <p className="border-t border-abyss/15 pt-5 text-xs leading-relaxed text-ink-soft">

        MediVision is intended for educational and research
        purposes only. Model predictions and confidence scores
        are not medical diagnoses.

      </p>

    </div>
  )
}
