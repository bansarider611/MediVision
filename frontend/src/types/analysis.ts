/** Normalised prediction. Every field comes from the real API response. */
export interface PredictionResult {
  /** Class label exactly as returned by the API. */
  label: string
  /** Model output score in the range 0–1, or null if the API did not provide it. */
  confidence: number | null
  /** Image URL (data URL or http URL) of the Grad-CAM visualisation, if returned. */
  gradcamUrl: string | null
}

export interface AnalysisRecord {
  id: string
  createdAt: number
  fileName: string
  fileSize: number
  width: number
  height: number
  /** Object URL of the uploaded image. Lives in memory only. */
  imageUrl: string
  result: PredictionResult
}

export type BackendStatus = 'not-configured' | 'unchecked' | 'checking' | 'online' | 'offline'
