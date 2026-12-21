import { createContext, useContext } from 'react'
import type { AnalysisRecord } from '@/types/analysis'

export interface AnalysisContextValue {
  /** Newest first. Held in memory only — cleared on reload. */
  analyses: AnalysisRecord[]
  addAnalysis: (record: Omit<AnalysisRecord, 'id' | 'createdAt'>) => AnalysisRecord
  getAnalysis: (id: string) => AnalysisRecord | undefined
}

export const AnalysisContext = createContext<AnalysisContextValue | null>(null)

export function useAnalyses() {
  const value = useContext(AnalysisContext)
  if (!value) throw new Error('useAnalyses must be used inside <AnalysisProvider>')
  return value
}
