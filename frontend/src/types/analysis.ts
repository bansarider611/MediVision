
/** Supported model prediction classes. */
export type PredictionClass = 'NORMAL' | 'PNEUMONIA'

/** Class probabilities returned by FastAPI. */
export interface ClassProbabilities {
  NORMAL: number
  PNEUMONIA: number
}

/** Grad-CAM response from the backend. */
export interface GradCAMResponse {
  target_class: PredictionClass
  heatmap_available: boolean
  heatmap_base64: string | null
  overlay_base64: string
  width: number
  height: number
  alpha: number
  image_format: 'PNG'
}

/** Complete response from POST /analyze. */
export interface AnalysisResponse {
  analysis_id: string | null
  prediction: PredictionClass
  confidence: number
  probabilities: ClassProbabilities
  gradcam: GradCAMResponse
  processing_time_ms: number
  disclaimer: string
}

/** Normalized prediction used by the frontend. */
export interface PredictionResult {
  analysisId?: string | null

  label: string
  confidence: number | null
  gradcamUrl: string | null

  probabilities?: ClassProbabilities
  heatmapUrl?: string | null
  overlayUrl?: string | null
  targetClass?: PredictionClass
  heatmapAvailable?: boolean
  processingTimeMs?: number
  disclaimer?: string
}

/** Full analysis available in the current session. */
export interface AnalysisRecord {
  id: string
  createdAt: number
  fileName: string
  fileSize: number
  width: number
  height: number
  imageUrl: string
  result: PredictionResult
}

/** Persistent metadata returned by GET /history. */
export interface SavedAnalysis {
  id: string
  prediction: PredictionClass
  confidence: number
  probabilities: ClassProbabilities
  processing_time_ms: number
  heatmap_available: boolean
  image_width: number
  image_height: number
  created_at: string

  file_name: string | null
  images_available: boolean
  thumbnail_url: string | null
}

/** Paginated database history response. */
export interface HistoryResponse {
  total: number
  skip: number
  limit: number
  items: SavedAnalysis[]
}

/** Delete endpoint response. */
export interface DeleteHistoryResponse {
  id: string
  message: string
}

/** History loading status. */
export type HistoryStatus =
  | 'idle'
  | 'loading'
  | 'ready'
  | 'disabled'
  | 'error'

/** Backend connectivity status. */
export type BackendStatus =
  | 'not-configured'
  | 'unchecked'
  | 'checking'
  | 'online'
  | 'offline'
