import { apiConfig, isApiConfigured, responseKeys } from '@/lib/config'
import type { BackendStatus, PredictionResult } from '@/types/analysis'

export type ApiErrorKind =
  | 'not-configured'
  | 'network'
  | 'timeout'
  | 'http'
  | 'invalid-response'
  | 'aborted'

export class ApiError extends Error {
  readonly kind: ApiErrorKind
  readonly status?: number

  constructor(kind: ApiErrorKind, message: string, status?: number) {
    super(message)
    this.name = 'ApiError'
    this.kind = kind
    this.status = status
  }
}

function url(path: string) {
  return `${apiConfig.baseUrl}${path.startsWith('/') ? path : `/${path}`}`
}

/** fetch() with a timeout and caller cancellation, mapped to ApiError kinds. */
async function request(input: string, init: RequestInit, signal?: AbortSignal): Promise<Response> {
  const controller = new AbortController()
  let timedOut = false
  const timer = window.setTimeout(() => {
    timedOut = true
    controller.abort()
  }, apiConfig.timeoutMs)
  const onAbort = () => controller.abort()
  signal?.addEventListener('abort', onAbort)
  if (signal?.aborted) controller.abort()

  try {
    const response = await fetch(input, { ...init, signal: controller.signal })
    if (init.method === 'GET' || !response.body) return response
    const body = await response.arrayBuffer()
    return new Response(body, { status: response.status, statusText: response.statusText, headers: response.headers })
  } catch {
    if (timedOut) throw new ApiError('timeout', 'The analysis server took too long to respond.')
    if (signal?.aborted) throw new ApiError('aborted', 'The request was cancelled.')
    throw new ApiError('network', 'Could not reach the analysis server.')
  } finally {
    window.clearTimeout(timer)
    signal?.removeEventListener('abort', onAbort)
  }
}

/**
 * Health check. Only runs when a health path has been confirmed and
 * configured; otherwise reports an honest "not checked" state.
 */
export async function checkHealth(signal?: AbortSignal): Promise<BackendStatus> {
  if (!isApiConfigured) return 'not-configured'
  if (!apiConfig.healthPath) return 'unchecked'
  try {
    const response = await request(url(apiConfig.healthPath), { method: 'GET' }, signal)
    return response.ok ? 'online' : 'offline'
  } catch (error) {
    if (error instanceof ApiError && error.kind === 'aborted') throw error
    return 'offline'
  }
}

function firstValue(source: Record<string, unknown>, keys: readonly string[]): unknown {
  for (const key of keys) {
    if (key in source && source[key] !== null && source[key] !== undefined) return source[key]
  }
  return undefined
}

/** Accepts data URLs, absolute URLs, server-relative paths or bare base64. */
function toImageUrl(value: unknown): string | null {
  if (typeof value !== 'string' || value.length === 0) return null
  if (/^data:image\/(?:png|jpeg|webp);base64,[A-Za-z0-9+/=\s]+$/i.test(value)) return value
  if (/^https?:\/\//i.test(value) || value.startsWith('/')) {
    try {
      const candidate = new URL(value, apiConfig.baseUrl + '/')
      const backend = new URL(apiConfig.baseUrl)
      return candidate.origin === backend.origin && (candidate.protocol === 'https:' || (candidate.protocol === 'http:' && ['localhost', '127.0.0.1'].includes(candidate.hostname))) ? candidate.href : null
    } catch { return null }
  }
  return /^[A-Za-z0-9+/=\s]+$/.test(value) ? `data:image/png;base64,${value}` : null
}

/** Only interpret a confidence value after the server scale has been confirmed. */
function toConfidence(value: unknown): number | null {
  if (typeof value !== 'number' || !Number.isFinite(value) || value < 0) return null
  if (apiConfig.confidenceScale === 'fraction' && value <= 1) return value
  if (apiConfig.confidenceScale === 'percent' && value <= 100) return value / 100
  return null
}

/**
 * The single place that translates the (UNCONFIRMED) backend response into
 * the app's PredictionResult. A response without a class label is rejected —
 * the app never fabricates a prediction.
 */
export function parsePrediction(raw: unknown): PredictionResult {
  if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) {
    throw new ApiError('invalid-response', 'The server response was not a JSON object.')
  }
  const body = raw as Record<string, unknown>
  const label = firstValue(body, responseKeys.label)
  if (typeof label !== 'string' || label.trim() === '') {
    throw new ApiError('invalid-response', 'The server response did not include a predicted class.')
  }
  const normalized = label.trim().toLowerCase()
  if (normalized !== 'normal' && normalized !== 'pneumonia') throw new ApiError('invalid-response', 'Unrecognized class label.')
  return {
    label: normalized === 'normal' ? 'Normal' : 'Pneumonia',
    confidence: toConfidence(firstValue(body, responseKeys.confidence)),
    gradcamUrl: toImageUrl(firstValue(body, responseKeys.gradcam)),
  }
}

async function readErrorDetail(response: Response): Promise<string | undefined> {
  try {
    const data: unknown = await response.json()
    if (typeof data === 'object' && data !== null && 'detail' in data) {
      const detail = (data as { detail: unknown }).detail
      if (typeof detail === 'string') return detail
    }
  } catch {
    /* body was not JSON */
  }
  return undefined
}

/** Uploads the image as multipart/form-data and returns the real prediction. */
export async function predict(file: File, signal?: AbortSignal): Promise<PredictionResult> {
  if (!isApiConfigured) {
    throw new ApiError('not-configured', 'No backend URL is configured.')
  }
  const form = new FormData()
  form.append(apiConfig.fileField, file, file.name)

  const response = await request(url(apiConfig.predictPath), { method: 'POST', body: form }, signal)
  if (!response.ok) {
    const detail = await readErrorDetail(response)
    throw new ApiError(
      'http',
      detail ?? `The server returned an error (HTTP ${response.status}).`,
      response.status,
    )
  }
  let data: unknown
  try {
    data = await response.json()
  } catch {
    throw new ApiError('invalid-response', 'The server response was not valid JSON.')
  }
  return parsePrediction(data)
}

export function describeApiError(error: unknown): string {
  if (error instanceof ApiError) {
    switch (error.kind) {
      case 'not-configured':
        return 'The analysis service is unavailable. You can still preview an image.'
      case 'network':
        return 'The analysis service could not be reached. Please try again later.'
      case 'timeout':
        return 'The analysis service took too long to respond. Please try again.'
      case 'http':
        return error.status === 429 ? 'Too many requests. Please wait and try again.' : error.status === 413 ? 'This file is too large for the analysis service.' : 'The analysis service could not process this request. Please try again.'
      case 'invalid-response':
        return 'The analysis service returned an unreadable response. No prediction is available.'
      case 'aborted':
        return 'Analysis cancelled.'
    }
  }
  return 'Something went wrong while analysing the image. Try again.'
}
