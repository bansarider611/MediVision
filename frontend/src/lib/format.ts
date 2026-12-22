
const dateFormatter = new Intl.DateTimeFormat(undefined, {
  dateStyle: 'medium',
  timeStyle: 'short',
})

export function formatDateTime(timestamp: number) {
  return dateFormatter.format(new Date(timestamp))
}

/** Format a model score between 0 and 1. */
export function formatConfidence(confidence: number | null) {
  if (
    confidence === null ||
    !Number.isFinite(confidence) ||
    confidence < 0 ||
    confidence > 1
  ) {
    return 'Not provided'
  }

  const percent = confidence * 100

  if (confidence > 0 && percent < 0.01) {
    return '<0.01%'
  }

  if (percent > 99.99) {
    return '>99.99%'
  }

  return `${percent.toFixed(2)}%`
}

/** Format backend processing time. */
export function formatProcessingTime(milliseconds: number) {
  if (!Number.isFinite(milliseconds) || milliseconds < 0) {
    return 'Not provided'
  }

  if (milliseconds >= 1000) {
    return `${(milliseconds / 1000).toFixed(2)} s`
  }

  return `${milliseconds.toFixed(2)} ms`
}
