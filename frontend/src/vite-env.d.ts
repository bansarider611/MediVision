/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string
  readonly VITE_API_PREDICT_PATH?: string
  readonly VITE_API_HEALTH_PATH?: string
  readonly VITE_API_FILE_FIELD?: string
  readonly VITE_API_TIMEOUT_MS?: string
  readonly VITE_API_CONFIDENCE_SCALE?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
