import { apiConfig, isApiConfigured } from '@/lib/config'

import type {
  BackendStatus,
  PredictionResult,
  PredictionClass,
} from '@/types/analysis'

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

/**
 * The single place that translates the (UNCONFIRMED) backend response into
 * the app's PredictionResult. A response without a class label is rejected —
 * the app never fabricates a prediction.
 */

/** Check whether a value is a JSON object. */
function isObject(
  value: unknown
): value is Record<string, unknown> {
  return (
    typeof value === 'object' &&
    value !== null &&
    !Array.isArray(value)
  )
}


/** Validate a probability between 0 and 1. */
function isProbability(value: unknown): value is number {
  return (
    typeof value === 'number' &&
    Number.isFinite(value) &&
    value >= 0 &&
    value <= 1
  )
}


/** Convert backend Base64 PNG into an image URL. */
function toPngUrl(value: unknown): string | null {
  if (
    typeof value !== 'string' ||
    value.length === 0 ||
    !/^[A-Za-z0-9+/]+={0,2}$/.test(value) ||
    value.length % 4 !== 0 ||
    !value.startsWith('iVBORw0KGgo')
  ) {
    return null
  }

  return `data:image/png;base64,${value}`
}


/** Convert the real FastAPI response into frontend data. */
export function parsePrediction(
  raw: unknown
): PredictionResult {

  if (!isObject(raw)) {
    throw new ApiError(
      'invalid-response',
      'Invalid analysis response.'
    )
  }

  // 1. Validate predicted class

  const prediction = raw.prediction

  if (
    prediction !== 'NORMAL' &&
    prediction !== 'PNEUMONIA'
  ) {
    throw new ApiError(
      'invalid-response',
      'Unrecognized prediction class.'
    )
  }

  // 2. Validate confidence

  const confidence = raw.confidence

  if (!isProbability(confidence)) {
    throw new ApiError(
      'invalid-response',
      'Invalid confidence score.'
    )
  }

  // 3. Validate class probabilities

  const probabilities = raw.probabilities

  if (
    !isObject(probabilities) ||
    !isProbability(probabilities.NORMAL) ||
    !isProbability(probabilities.PNEUMONIA)
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid class probabilities.'
    )
  }

  const normal = probabilities.NORMAL
  const pneumonia = probabilities.PNEUMONIA

  if (Math.abs(normal + pneumonia - 1) > 0.000001) {
    throw new ApiError(
      'invalid-response',
      'Class probabilities do not sum to one.'
    )
  }

  const expectedClass: PredictionClass =
    normal >= pneumonia ? 'NORMAL' : 'PNEUMONIA'

  if (
    prediction !== expectedClass ||
    Math.abs(confidence - Math.max(normal, pneumonia)) > 0.000001
  ) {
    throw new ApiError(
      'invalid-response',
      'Inconsistent prediction response.'
    )
  }

  // 4. Validate Grad-CAM response

  const gradcam = raw.gradcam

  if (
    !isObject(gradcam) ||
    gradcam.target_class !== prediction ||
    typeof gradcam.heatmap_available !== 'boolean' ||
    gradcam.image_format !== 'PNG'
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid Grad-CAM response.'
    )
  }

  const heatmapUrl = toPngUrl(gradcam.heatmap_base64)
  const overlayUrl = toPngUrl(gradcam.overlay_base64)

  if (
    !overlayUrl ||
    (gradcam.heatmap_available && !heatmapUrl) ||
    (!gradcam.heatmap_available &&
      gradcam.heatmap_base64 !== null)
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid Grad-CAM image data.'
    )
  }

  // 5. Validate processing time

  const processingTime = raw.processing_time_ms

  if (
    typeof processingTime !== 'number' ||
    !Number.isFinite(processingTime) ||
    processingTime < 0
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid processing time.'
    )
  }

  // 6. Validate disclaimer

  if (
    typeof raw.disclaimer !== 'string' ||
    raw.disclaimer.trim() === ''
  ) {
    throw new ApiError(
      'invalid-response',
      'Missing analysis disclaimer.'
    )
  }

  // 7. Return frontend-friendly result

  return {
    label:
      prediction === 'NORMAL'
        ? 'Normal'
        : 'Pneumonia',

    confidence,

    probabilities: {
      NORMAL: normal,
      PNEUMONIA: pneumonia,
    },

    gradcamUrl:
      gradcam.heatmap_available ? overlayUrl : null,

    heatmapUrl,
    overlayUrl,

    targetClass: prediction,

    heatmapAvailable: gradcam.heatmap_available,

    processingTimeMs: processingTime,

    disclaimer: raw.disclaimer,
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
