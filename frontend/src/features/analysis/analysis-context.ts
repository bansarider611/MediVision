
import { createContext, useContext } from 'react'

import type {
  AnalysisRecord,
  SavedAnalysis,
  HistoryStatus,
} from '@/types/analysis'


export interface AnalysisContextValue {

  /** Full analyses available in the current session. */
  analyses: AnalysisRecord[]

  /** Persistent metadata retrieved from SQLite. */
  savedAnalyses: SavedAnalysis[]

  /** Total number of saved database records. */
  historyTotal: number

  /** Current history loading status. */
  historyStatus: HistoryStatus

  /** History request error message. */
  historyError: string | null

  /** Add a completed analysis to the current session. */
  addAnalysis: (
    record: Omit<AnalysisRecord, 'id' | 'createdAt'>
  ) => AnalysisRecord

  /** Retrieve a full current-session analysis. */
  getAnalysis: (
    id: string
  ) => AnalysisRecord | undefined

  /** Refresh persistent history from FastAPI. */
  refreshHistory: () => Promise<void>

  /** Delete a persistent or session-only analysis. */
  removeAnalysis: (id: string) => Promise<void>
}


export const AnalysisContext =
  createContext<AnalysisContextValue | null>(null)


export function useAnalyses() {

  const value = useContext(AnalysisContext)

  if (!value) {

    throw new Error(
      'useAnalyses must be used inside <AnalysisProvider>'
    )
  }

  return value
}
