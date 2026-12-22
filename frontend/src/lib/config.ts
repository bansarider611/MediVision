
/**
 * Central configuration for the MediVision frontend.
 * Environment variables can override local API defaults.
 */

const env = import.meta.env

const configuredBase = (
  env.VITE_API_BASE_URL ?? ''
).trim().replace(/\/+$/, '')

/**
 * Allow HTTPS URLs and local HTTP development servers.
 */
function safeApiBase(value: string) {
  try {
    const url = new URL(value)

    if (
      url.username ||
      url.password ||
      url.search ||
      url.hash
    ) {
      return ''
    }

    if (
      url.protocol === 'https:' ||
      (
        url.protocol === 'http:' &&
        ['localhost', '127.0.0.1', '[::1]']
          .includes(url.hostname)
      )
    ) {
      return value
    }

  } catch {
    // Invalid or unconfigured backend URL
  }

  return ''
}


// API configuration

export const apiConfig = {
  baseUrl: safeApiBase(configuredBase),

  predictPath:
    env.VITE_API_PREDICT_PATH ?? '/analyze',

  healthPath:
    env.VITE_API_HEALTH_PATH ?? '/',

  historyPath:
    env.VITE_API_HISTORY_PATH ?? '/history',

  fileField:
    env.VITE_API_FILE_FIELD ?? 'file',

  confidenceScale:
    env.VITE_API_CONFIDENCE_SCALE ?? 'fraction',

  timeoutMs:
    Number(env.VITE_API_TIMEOUT_MS ?? 60000) || 60000,

} as const


// Check whether the backend is configured

export const isApiConfigured =
  apiConfig.baseUrl.length > 0


// Existing response adapter keys

export const responseKeys = {
  label: ['prediction', 'predicted_class', 'label', 'class'],

  confidence: ['confidence', 'probability', 'score'],

  gradcam: ['gradcam', 'grad_cam', 'heatmap', 'gradcam_image'],

} as const


// Image upload restrictions

export const uploadLimits = {
  maxBytes: 5 * 1024 * 1024,

  maxMegabytes: 5,

  mimeTypes: ['image/png', 'image/jpeg'],

  extensions: ['png', 'jpg', 'jpeg'],

} as const
