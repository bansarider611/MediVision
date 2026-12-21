import { useEffect } from 'react'

/** Sets a per-page document title. */
export function useDocumentTitle(title: string) {
  useEffect(() => {
    const previous = document.title
    document.title = title === 'MediVision' ? 'MediVision — See what the model sees' : `${title} — MediVision`
    return () => {
      document.title = previous
    }
  }, [title])
}
