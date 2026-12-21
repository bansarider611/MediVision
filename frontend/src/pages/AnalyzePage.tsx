import { useCallback, useEffect, useRef, useState, type DragEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { CircleAlert, FileImage, RefreshCw, Trash2, UploadCloud, X } from 'lucide-react'
import { PageHeader } from '@/components/layout/PageHeader'
import { Button } from '@/components/ui/Button'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { StatusChip } from '@/components/ui/StatusChip'
import { useAnalyses } from '@/features/analysis/analysis-context'
import { useBackendStatus } from '@/hooks/useBackendStatus'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { ApiError, describeApiError, predict } from '@/services/api'
import { isApiConfigured, uploadLimits } from '@/lib/config'
import { cn } from '@/lib/cn'
import { decodeImage, formatFileSize, validateImageFile, type DecodedImage } from '@/lib/validation'

type Phase = 'idle' | 'reading' | 'processing'

export default function AnalyzePage() {
  useDocumentTitle('New analysis')
  const navigate = useNavigate()
  const { addAnalysis } = useAnalyses()
  const { status, recheck } = useBackendStatus()

  const inputRef = useRef<HTMLInputElement>(null)
  const abortRef = useRef<AbortController | null>(null)
  // Object URL that this page still owns (not yet handed to a saved analysis).
  const ownedUrlRef = useRef<string | null>(null)

  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<DecodedImage | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [phase, setPhase] = useState<Phase>('idle')
  const [dragOver, setDragOver] = useState(false)

  const releasePreview = useCallback(() => {
    if (ownedUrlRef.current) URL.revokeObjectURL(ownedUrlRef.current)
    ownedUrlRef.current = null
  }, [])

  useEffect(
    () => () => {
      abortRef.current?.abort()
      releasePreview()
    },
    [releasePreview],
  )

  const busy = phase !== 'idle'

  const accept = async (candidate: File | undefined) => {
    if (!candidate) return
    setError(null)
    const check = validateImageFile(candidate)
    if (!check.ok) {
      setError(check.message)
      return
    }
    setPhase('reading')
    try {
      const decoded = await decodeImage(candidate)
      releasePreview()
      ownedUrlRef.current = decoded.url
      setFile(candidate)
      setPreview(decoded)
    } catch {
      setError('We couldn’t read that image, or it exceeds the supported dimensions. Choose another image.')
    } finally {
      setPhase('idle')
    }
  }

  const remove = () => {
    releasePreview()
    setFile(null)
    setPreview(null)
    setError(null)
  }

  const onDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setDragOver(false)
    if (busy) return
    if (event.dataTransfer.files.length > 1) {
      setError('Select a single image at a time.')
      return
    }
    void accept(event.dataTransfer.files[0])
  }

  const analyze = async () => {
    if (!file || !preview || !isApiConfigured || status === 'offline' || status === 'checking') return
    setError(null)
    setPhase('processing')
    const controller = new AbortController()
    abortRef.current = controller
    try {
      const result = await predict(file, controller.signal)
      const record = addAnalysis({
        fileName: file.name,
        fileSize: file.size,
        width: preview.width,
        height: preview.height,
        imageUrl: preview.url,
        result,
      })
      ownedUrlRef.current = null // ownership moves to the saved analysis
      navigate(`/app/analysis/${record.id}`)
    } catch (caught) {
      if (caught instanceof ApiError && caught.kind === 'aborted') {
        setError(null)
      } else {
        setError(describeApiError(caught))
        if (caught instanceof ApiError && caught.kind === 'network') recheck()
      }
      setPhase('idle')
    }
  }

  const cancel = () => abortRef.current?.abort()

  const canAnalyze = Boolean(file) && isApiConfigured && !busy && status !== 'offline' && status !== 'checking'

  return (
    <div className="space-y-6">
      <PageHeader
        title="New analysis"
        description="Upload a chest X-ray. The model returns a classification and, when available, a Grad-CAM heatmap."
        action={
          <div className="flex items-center gap-3 text-[0.8125rem] text-ink-soft">
            <span>Analysis service</span>
            <StatusChip status={status} />
          </div>
        }
      />

      {(!isApiConfigured || status === 'offline') && (
        <p role="status" className="flex items-start gap-3 border border-abyss/15 bg-white p-4 text-[0.9375rem] leading-relaxed text-abyss">
          <CircleAlert aria-hidden="true" className="mt-0.5 size-5 shrink-0 text-warn" />
          <span>
            <strong className="font-semibold">Analysis service unavailable.</strong> You can still preview a sample image.
            {isApiConfigured && <button type="button" onClick={recheck} className="ml-2 font-semibold text-teal-ink underline underline-offset-4">Try reconnecting</button>}
          </span>
        </p>
      )}

      {error && (
        <div role="alert" className="flex items-start gap-3 border border-danger/50 bg-white p-4 text-[0.9375rem] leading-relaxed text-abyss">
          <CircleAlert aria-hidden="true" className="mt-0.5 size-5 shrink-0 text-danger" />
          <p className="flex-1">
            <strong className="font-semibold text-danger">Couldn’t continue.</strong> {error}
          </p>
          <button type="button" onClick={() => setError(null)} aria-label="Dismiss message" className="-m-2 grid size-11 place-items-center text-ink-soft hover:text-abyss">
            <X aria-hidden="true" className="size-4" />
          </button>
        </div>
      )}

      <div className="flex items-start gap-2 text-sm leading-relaxed text-ink-soft"><CircleAlert className="mt-0.5 size-4 shrink-0 text-teal-ink" aria-hidden="true" /> Use only de-identified educational chest radiographs. Do not upload personal patient information.</div>

      <input
        ref={inputRef}
        type="file"
        hidden
        accept=".png,.jpg,.jpeg,image/png,image/jpeg"
        onChange={(event) => {
          void accept(event.target.files?.[0])
          event.target.value = ''
        }}
      />

      {!preview ? (
        <div
          onDragEnter={(event) => {
            event.preventDefault()
            setDragOver(true)
          }}
          onDragOver={(event) => event.preventDefault()}
          onDragLeave={() => setDragOver(false)}
          onDrop={onDrop}
          className={cn(
            'relative grid min-h-[19rem] place-items-center rounded-md border border-dashed bg-white p-6 text-center transition-colors duration-300',
            dragOver ? 'border-abyss bg-sage/40' : 'border-abyss/40',
          )}
        >
          <div className="max-w-sm">
            <UploadCloud aria-hidden="true" className="mx-auto size-10 text-teal-ink" strokeWidth={1.25} />
            <p className="mt-5 font-display text-xl font-semibold tracking-tight text-abyss">
              {dragOver ? 'Release to add the image' : 'Drag a chest X-ray here'}
            </p>
            <p className="mt-2 text-[0.9375rem] text-ink-soft">
              PNG, JPG or JPEG · up to {uploadLimits.maxMegabytes} MB · one image at a time
            </p>
            <Button className="mt-6" onClick={() => inputRef.current?.click()} disabled={busy}>
              {phase === 'reading' ? 'Reading image…' : 'Browse files'}
            </Button>
          </div>
        </div>
      ) : (
        <div className="grid gap-8 lg:grid-cols-12">
          <div
            data-surface="dark"
            className="texture-grain relative aspect-[4/3] overflow-hidden rounded-md imaging-surface lg:col-span-8"
          >
            <img
              src={preview.url}
              alt={`Uploaded image preview: ${file?.name ?? 'selected file'}`}
              className={cn('absolute inset-0 size-full object-contain transition-opacity duration-500', phase === 'processing' && 'opacity-60')}
            />
            {phase === 'processing' && (
              <span aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden">
                <span className="sweep absolute inset-0 border-b border-sand bg-gradient-to-b from-transparent to-sand/15" />
              </span>
            )}
            <span className="absolute left-3 top-3 bg-abyss/85 px-2.5 py-1 text-[0.6875rem] font-medium uppercase tracking-[0.12em] text-porcelain">
              Uploaded image
            </span>
          </div>

          <div className="workspace-panel flex flex-col justify-between gap-6 p-5 lg:col-span-4">
            <div>
              <div className="flex items-start gap-3">
                <FileImage aria-hidden="true" className="mt-0.5 size-5 shrink-0 text-teal-ink" strokeWidth={1.5} />
                <div className="min-w-0">
                  <p className="truncate font-medium text-abyss">{file?.name}</p>
                  <p className="text-[0.8125rem] text-ink-soft">
                    {file ? formatFileSize(file.size) : ''} · {preview.width} × {preview.height} px
                  </p>
                </div>
              </div>
              <p className="mt-6 border-t border-abyss/12 pt-5 text-[0.8125rem] leading-5 text-ink-soft">
                This is a file preview. MediVision cannot verify that the image is a chest radiograph. Do not use the result for medical decisions.
              </p>
            </div>

            <div className="space-y-3">
              <p role="status" aria-live="polite" className="min-h-5 text-[0.875rem] font-medium text-abyss">
                {phase === 'processing' && 'Analysing… waiting for the model.'}
              </p>
              {phase === 'processing' ? (
                <Button variant="secondary" size="lg" className="w-full" onClick={cancel}>
                  Cancel analysis
                </Button>
              ) : (
                <Button size="lg" arrow className="w-full" onClick={analyze} disabled={!canAnalyze} aria-describedby="analyze-note">
                  Analyse image
                </Button>
              )}
              <p id="analyze-note" className="text-[0.8125rem] text-ink-soft">
                {!isApiConfigured || status === 'offline' ? 'Analysis is currently unavailable.' : status === 'checking' ? 'Checking service availability…' : 'Submitting sends the image to the analysis service.'}
              </p>
              <div className="flex gap-3">
                <Button variant="secondary" size="sm" className="flex-1" onClick={() => inputRef.current?.click()} disabled={busy}>
                  <RefreshCw aria-hidden="true" className="size-4" /> Replace
                </Button>
                <Button variant="secondary" size="sm" className="flex-1" onClick={remove} disabled={busy}>
                  <Trash2 aria-hidden="true" className="size-4" /> Remove
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      <Disclaimer className="border-t border-abyss/12 pt-6" />
    </div>
  )
}
