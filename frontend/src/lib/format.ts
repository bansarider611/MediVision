const dateFormatter = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' })

export function formatDateTime(timestamp: number) {
  return dateFormatter.format(new Date(timestamp))
}

/** `confidence` is 0–1 (or null). */
export function formatConfidence(confidence: number | null) {
  if (confidence === null) return 'Not provided'
  return `${(confidence * 100).toFixed(1)}%`
}
