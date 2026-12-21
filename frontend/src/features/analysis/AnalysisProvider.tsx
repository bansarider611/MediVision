import { useCallback, useMemo, useState, type ReactNode } from 'react'
import type { AnalysisRecord } from '@/types/analysis'
import { AnalysisContext, type AnalysisContextValue } from './analysis-context'

function createId() {
  if (typeof crypto !== 'undefined' && 'randomUUID' in crypto) return crypto.randomUUID()
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`
}

/**
 * Session-only store of completed analyses. Images and results are kept in
 * memory (never written to storage) so nothing medical-adjacent is persisted
 * in the browser. A real history endpoint would replace this provider.
 */
export function AnalysisProvider({ children }: { children: ReactNode }) {
  const [analyses, setAnalyses] = useState<AnalysisRecord[]>([])

  const addAnalysis = useCallback<AnalysisContextValue['addAnalysis']>((partial) => {
    const record: AnalysisRecord = { ...partial, id: createId(), createdAt: Date.now() }
    setAnalyses((current) => [record, ...current])
    return record
  }, [])

  const getAnalysis = useCallback(
    (id: string) => analyses.find((item) => item.id === id),
    [analyses],
  )

  const value = useMemo(
    () => ({ analyses, addAnalysis, getAnalysis }),
    [analyses, addAnalysis, getAnalysis],
  )

  return <AnalysisContext.Provider value={value}>{children}</AnalysisContext.Provider>
}
