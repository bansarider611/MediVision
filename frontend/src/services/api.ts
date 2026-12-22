
import { apiConfig, isApiConfigured } from '@/lib/config'

import type {
  BackendStatus,
  PredictionResult,
  PredictionClass,
  SavedAnalysis,
  HistoryResponse,
  DeleteHistoryResponse,
} from '@/types/analysis'


// ==============================
// API Error Handling
// ==============================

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

  constructor(
    kind: ApiErrorKind,
    message: string,
    status?: number
  ) {
    super(message)

    this.name = 'ApiError'
    this.kind = kind
    this.status = status
  }
}


function url(path: string) {
  return `${apiConfig.baseUrl}${path.startsWith('/') ? path : `/${path}`}`
}


// ==============================
// HTTP Request Helper
// ==============================

async function request(
  input: string,
  init: RequestInit,
  signal?: AbortSignal
): Promise<Response> {

  const controller = new AbortController()

  let timedOut = false

  const timer = window.setTimeout(() => {
    timedOut = true
    controller.abort()
  }, apiConfig.timeoutMs)

  const onAbort = () => controller.abort()

  signal?.addEventListener('abort', onAbort)

  if (signal?.aborted) {
    controller.abort()
  }

  try {

    const response = await fetch(input, {
      ...init,
      signal: controller.signal,
    })

    if (!response.body) {
      return response
    }

    const body = await response.arrayBuffer()

    return new Response(body, {
      status: response.status,
      statusText: response.statusText,
      headers: response.headers,
    })

  } catch {

    if (timedOut) {
      throw new ApiError(
        'timeout',
        'The analysis server took too long to respond.'
      )
    }

    if (signal?.aborted) {
      throw new ApiError(
        'aborted',
        'The request was cancelled.'
      )
    }

    throw new ApiError(
      'network',
      'Could not reach the analysis server.'
    )

  } finally {

    window.clearTimeout(timer)

    signal?.removeEventListener(
      'abort',
      onAbort
    )
  }
}


// ==============================
// Health Check
// ==============================

export async function checkHealth(
  signal?: AbortSignal
): Promise<BackendStatus> {

  if (!isApiConfigured) {
    return 'not-configured'
  }

  if (!apiConfig.healthPath) {
    return 'unchecked'
  }

  try {

    const response = await request(
      url(apiConfig.healthPath),
      { method: 'GET' },
      signal
    )

    return response.ok
      ? 'online'
      : 'offline'

  } catch (error) {

    if (
      error instanceof ApiError &&
      error.kind === 'aborted'
    ) {
      throw error
    }

    return 'offline'
  }
}


// ==============================
// Validation Helpers
// ==============================

function isObject(
  value: unknown
): value is Record<string, unknown> {

  return (
    typeof value === 'object' &&
    value !== null &&
    !Array.isArray(value)
  )
}


function isProbability(
  value: unknown
): value is number {

  return (
    typeof value === 'number' &&
    Number.isFinite(value) &&
    value >= 0 &&
    value <= 1
  )
}


function isNonNegativeNumber(
  value: unknown
): value is number {

  return (
    typeof value === 'number' &&
    Number.isFinite(value) &&
    value >= 0
  )
}


function isPositiveInteger(
  value: unknown
): value is number {

  return (
    typeof value === 'number' &&
    Number.isInteger(value) &&
    value > 0
  )
}


function isUuid(
  value: unknown
): value is string {

  return (
    typeof value === 'string' &&
    /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(value)
  )
}


function toPngUrl(
  value: unknown
): string | null {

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


// ==============================
// Prediction Validation
// ==============================


function parsePredictionFields(
  raw: Record<string, unknown>
): {
  prediction: PredictionClass
  confidence: number
  probabilities: {
    NORMAL: number
    PNEUMONIA: number
  }
} {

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

  const confidence = raw.confidence

  if (!isProbability(confidence)) {
    throw new ApiError(
      'invalid-response',
      'Invalid confidence score.'
    )
  }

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

  if (
    Math.abs(normal + pneumonia - 1) > 0.000001
  ) {
    throw new ApiError(
      'invalid-response',
      'Class probabilities do not sum to one.'
    )
  }

  const expectedClass: PredictionClass =
    normal >= pneumonia
      ? 'NORMAL'
      : 'PNEUMONIA'

  if (
    prediction !== expectedClass ||
    Math.abs(
      confidence - Math.max(normal, pneumonia)
    ) > 0.000001
  ) {
    throw new ApiError(
      'invalid-response',
      'Inconsistent prediction response.'
    )
  }

  return {
    prediction,
    confidence,
    probabilities: {
      NORMAL: normal,
      PNEUMONIA: pneumonia,
    },
  }
}



// ==============================
// Parse AI Analysis Response
// ==============================

export function parsePrediction(
  raw: unknown
): PredictionResult {

  if (!isObject(raw)) {
    throw new ApiError(
      'invalid-response',
      'Invalid analysis response.'
    )
  }

  const {
    prediction,
    confidence,
    probabilities,
  } = parsePredictionFields(raw)

  const analysisId = raw.analysis_id ?? null

  if (
    analysisId !== null &&
    !isUuid(analysisId)
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid analysis ID.'
    )
  }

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

  const heatmapUrl = toPngUrl(
    gradcam.heatmap_base64
  )

  const overlayUrl = toPngUrl(
    gradcam.overlay_base64
  )

  if (
    !overlayUrl ||
    (gradcam.heatmap_available && !heatmapUrl) ||
    (
      !gradcam.heatmap_available &&
      gradcam.heatmap_base64 !== null
    )
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid Grad-CAM image data.'
    )
  }

  const processingTime = raw.processing_time_ms

  if (!isNonNegativeNumber(processingTime)) {
    throw new ApiError(
      'invalid-response',
      'Invalid processing time.'
    )
  }

  if (
    typeof raw.disclaimer !== 'string' ||
    raw.disclaimer.trim() === ''
  ) {
    throw new ApiError(
      'invalid-response',
      'Missing analysis disclaimer.'
    )
  }

  return {

    analysisId,

    label:
      prediction === 'NORMAL'
        ? 'Normal'
        : 'Pneumonia',

    confidence,

    probabilities,

    gradcamUrl:
      gradcam.heatmap_available
        ? overlayUrl
        : null,

    heatmapUrl,

    overlayUrl,

    targetClass: prediction,

    heatmapAvailable: gradcam.heatmap_available,

    processingTimeMs: processingTime,

    disclaimer: raw.disclaimer,
  }
}


// ==============================
// Parse Saved History Record
// ==============================

function parseSavedAnalysis(
  raw: unknown
): SavedAnalysis {

  if (!isObject(raw)) {
    throw new ApiError(
      'invalid-response',
      'Invalid saved analysis.'
    )
  }

  const fields = parsePredictionFields(raw)

  const fileName = raw.file_name ?? null
  const imagesAvailable = raw.images_available ?? false
  const thumbnailUrl = raw.thumbnail_url ?? null

  if (
    !isUuid(raw.id) ||
    !isNonNegativeNumber(raw.processing_time_ms) ||
    typeof raw.heatmap_available !== 'boolean' ||
    !isPositiveInteger(raw.image_width) ||
    !isPositiveInteger(raw.image_height) ||
    typeof raw.created_at !== 'string' ||
    !Number.isFinite(Date.parse(raw.created_at)) ||
    (fileName !== null && typeof fileName !== 'string') ||
    typeof imagesAvailable !== 'boolean' ||
    (thumbnailUrl !== null && typeof thumbnailUrl !== 'string')
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid saved analysis metadata.'
    )
  }

  return {
    ...fields,

    id: raw.id,

    processing_time_ms: raw.processing_time_ms,

    heatmap_available: raw.heatmap_available,

    image_width: raw.image_width,

    image_height: raw.image_height,

    created_at: raw.created_at,

    file_name: fileName,

    images_available: imagesAvailable,

    thumbnail_url: thumbnailUrl,
  }
}



// ==============================
// JSON Response Helpers
// ==============================

async function readErrorDetail(
  response: Response
): Promise<string | undefined> {

  try {

    const data: unknown = await response.json()

    if (
      isObject(data) &&
      typeof data.detail === 'string'
    ) {
      return data.detail
    }

  } catch {
    // Response body was not JSON
  }

  return undefined
}


async function readJson(
  response: Response
): Promise<unknown> {

  if (!response.ok) {

    const detail = await readErrorDetail(response)

    throw new ApiError(
      'http',
      detail ?? `Server error (HTTP ${response.status}).`,
      response.status
    )
  }

  try {
    return await response.json()

  } catch {

    throw new ApiError(
      'invalid-response',
      'The server response was not valid JSON.'
    )
  }
}


function ensureConfigured() {

  if (!isApiConfigured) {

    throw new ApiError(
      'not-configured',
      'No backend URL is configured.'
    )
  }
}


// ==============================
// POST /analyze
// ==============================

export async function predict(
  file: File,
  signal?: AbortSignal
): Promise<PredictionResult> {

  ensureConfigured()

  const form = new FormData()

  form.append(
    apiConfig.fileField,
    file,
    file.name
  )

  const response = await request(
    url(apiConfig.predictPath),
    {
      method: 'POST',
      body: form,
    },
    signal
  )

  const data = await readJson(response)

  return parsePrediction(data)
}


// ==============================
// GET /history
// ==============================

export async function fetchHistory(
  skip = 0,
  limit = 100,
  signal?: AbortSignal
): Promise<HistoryResponse> {

  ensureConfigured()

  const params = new URLSearchParams({
    skip: String(skip),
    limit: String(limit),
  })

  const response = await request(
    url(`${apiConfig.historyPath}?${params}`),
    { method: 'GET', cache: 'no-store' },
    signal
  )

  const data = await readJson(response)

  if (
    !isObject(data) ||
    !isNonNegativeNumber(data.total) ||
    !Number.isInteger(data.total) ||
    !isNonNegativeNumber(data.skip) ||
    !Number.isInteger(data.skip) ||
    !isPositiveInteger(data.limit) ||
    data.limit > 100 ||
    !Array.isArray(data.items)
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid history response.'
    )
  }

  return {
    total: data.total,
    skip: data.skip,
    limit: data.limit,
    items: data.items.map(parseSavedAnalysis),
  }
}


// ==============================
// GET /history/{id}
// ==============================

export async function fetchSavedAnalysis(
  id: string,
  signal?: AbortSignal
): Promise<SavedAnalysis> {

  ensureConfigured()

  const response = await request(
    url(`${apiConfig.historyPath}/${encodeURIComponent(id)}`),
    { method: 'GET', cache: 'no-store' },
    signal
  )

  return parseSavedAnalysis(
    await readJson(response)
  )
}


// ==============================
// DELETE /history/{id}
// ==============================

export async function deleteSavedAnalysis(
  id: string,
  signal?: AbortSignal
): Promise<DeleteHistoryResponse> {

  ensureConfigured()

  const response = await request(
    url(`${apiConfig.historyPath}/${encodeURIComponent(id)}`),
    { method: 'DELETE' },
    signal
  )

  const data = await readJson(response)

  if (
    !isObject(data) ||
    data.id !== id ||
    typeof data.message !== 'string'
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid deletion response.'
    )
  }

  return {
    id,
    message: data.message,
  }
}


// ==============================
// User-Friendly API Errors
// ==============================

export function describeApiError(
  error: unknown
): string {

  if (error instanceof ApiError) {

    switch (error.kind) {

      case 'not-configured':
        return 'The analysis service is unavailable. You can still preview an image.'

      case 'network':
        return 'The analysis service could not be reached. Please try again later.'

      case 'timeout':
        return 'The analysis service took too long to respond. Please try again.'

      case 'http':

        if (error.status === 429) {
          return 'Too many requests. Please wait and try again.'
        }

        if (error.status === 413) {
          return 'This file is too large for the analysis service.'
        }

        return 'The analysis service could not process this request. Please try again.'

      case 'invalid-response':
        return 'The analysis service returned an unreadable response.'

      case 'aborted':
        return 'Request cancelled.'
    }
  }

  return 'Something went wrong. Please try again.'
}

export function storedImageUrl(
  id: string,
  imageType: 'original' | 'thumbnail' | 'heatmap' | 'overlay'
): string {

  ensureConfigured()

  if (!isUuid(id)) {
    throw new ApiError(
      'invalid-response',
      'Invalid analysis ID.'
    )
  }

  return url(
    `${apiConfig.historyPath}/${encodeURIComponent(id)}/images/${imageType}`
  )
}


export async function fetchSavedResult(
  id: string,
  signal?: AbortSignal
): Promise<PredictionResult> {

  ensureConfigured()

  const response = await request(
    url(
      `${apiConfig.historyPath}/${encodeURIComponent(id)}/result`
    ),
    {
      method: 'GET',
      cache: 'no-store',
    },
    signal
  )

  const result = parsePrediction(
    await readJson(response)
  )

  if (result.analysisId !== id) {
    throw new ApiError(
      'invalid-response',
      'Saved analysis ID does not match.'
    )
  }

  return result
}


export async function fetchStoredOriginal(
  id: string,
  signal?: AbortSignal
): Promise<Blob> {

  const response = await request(
    storedImageUrl(id, 'original'),
    {
      method: 'GET',
      cache: 'no-store',
    },
    signal
  )

  if (!response.ok) {

    const detail = await readErrorDetail(response)

    throw new ApiError(
      'http',
      detail ?? 'Unable to retrieve original image.',
      response.status
    )
  }

  const blob = await response.blob()

  if (
    blob.size === 0 ||
    !['image/jpeg', 'image/png'].includes(blob.type)
  ) {
    throw new ApiError(
      'invalid-response',
      'Invalid stored image.'
    )
  }

  return blob
}