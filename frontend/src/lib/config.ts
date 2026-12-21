/**
 * Central, environment-driven configuration.
 *
 * Every value marked UNCONFIRMED is a placeholder until the FastAPI contract
 * is confirmed (see docs/BACKEND_INTEGRATION.md). Change them in `.env`, or
 * adjust the response key lists below — nothing else in the app hard-codes
 * the backend contract.
 */
const env = import.meta.env
const configuredBase = (env.VITE_API_BASE_URL ?? '').trim().replace(/\/+$/, '')

function safeApiBase(value: string) {
  try {
    const url = new URL(value)
    if (url.username || url.password || url.search || url.hash) return ''
    if (url.protocol === 'https:' || (url.protocol === 'http:' && ['localhost', '127.0.0.1', '[::1]'].includes(url.hostname))) return value
  } catch { /* invalid or unconfigured */ }
  return ''
}

export const apiConfig = {
  baseUrl: safeApiBase(configuredBase),
  /** UNCONFIRMED */
  predictPath: env.VITE_API_PREDICT_PATH ?? '/predict',
  /** UNCONFIRMED — empty means "do not health-check". */
  healthPath: env.VITE_API_HEALTH_PATH ?? '',
  /** UNCONFIRMED multipart field name. */
  fileField: env.VITE_API_FILE_FIELD ?? 'file',
  /** Confirm the API scale before showing a percentage. */
  confidenceScale: env.VITE_API_CONFIDENCE_SCALE ?? '',
  timeoutMs: Number(env.VITE_API_TIMEOUT_MS ?? 60000) || 60000,
} as const

export const isApiConfigured = apiConfig.baseUrl.length > 0

/**
 * UNCONFIRMED response keys. The adapter in `services/api.ts` reads the first
 * key that is present. Replace with the real schema once it is confirmed.
 */
export const responseKeys = {
  label: ['prediction', 'predicted_class', 'label', 'class'],
  confidence: ['confidence', 'probability', 'score'],
  gradcam: ['gradcam', 'grad_cam', 'heatmap', 'gradcam_image'],
} as const

export const uploadLimits = {
  maxBytes: 5 * 1024 * 1024,
  maxMegabytes: 5,
  mimeTypes: ['image/png', 'image/jpeg'],
  extensions: ['png', 'jpg', 'jpeg'],
} as const
