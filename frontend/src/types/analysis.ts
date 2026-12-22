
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
  prediction: PredictionClass
  confidence: number
  probabilities: ClassProbabilities
  gradcam: GradCAMResponse
  processing_time_ms: number
  disclaimer: string
}

/** Normalized prediction used by the frontend. */
export interface PredictionResult {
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

/** Analysis record stored in the current session. */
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

/** Backend connectivity status. */
export type BackendStatus =
  | 'not-configured'
  | 'unchecked'
  | 'checking'
  | 'online'
  | 'offline'
