
import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from 'react'

import type {
  AnalysisRecord,
  SavedAnalysis,
  HistoryStatus,
} from '@/types/analysis'

import {
  ApiError,
  fetchHistory,
  deleteSavedAnalysis,
  describeApiError,
} from '@/services/api'

import {
  AnalysisContext,
  type AnalysisContextValue,
} from './analysis-context'


// ==============================
// Generate Session ID
// ==============================

function createId() {

  if (
    typeof crypto !== 'undefined' &&
    'randomUUID' in crypto
  ) {
    return crypto.randomUUID()
  }

  return `${Date.now().toString(36)}-${Math.random()
    .toString(36)
    .slice(2, 10)}`
}


// ==============================
// Analysis Provider
// ==============================

export function AnalysisProvider({
  children,
}: {
  children: ReactNode
}) {

  // Full analyses with images remain in browser memory.

  const [analyses, setAnalyses] =
    useState<AnalysisRecord[]>([])


  // Persistent database metadata.

  const [savedAnalyses, setSavedAnalyses] =
    useState<SavedAnalysis[]>([])

  const [historyTotal, setHistoryTotal] =
    useState(0)

  const [historyStatus, setHistoryStatus] =
    useState<HistoryStatus>('idle')

  const [historyError, setHistoryError] =
    useState<string | null>(null)


  // Prevent outdated requests from overwriting newer data.

  const historyController =
    useRef<AbortController | null>(null)


  // ==============================
  // Fetch Persistent History
  // ==============================

  const refreshHistory = useCallback(async () => {

    historyController.current?.abort()

    const controller = new AbortController()

    historyController.current = controller

    setHistoryStatus('loading')

    setHistoryError(null)

    try {

      const records = new Map<string, SavedAnalysis>()

      let skip = 0

      let total = 0

      const limit = 100

      do {

        const response = await fetchHistory(
          skip,
          limit,
          controller.signal
        )

        if (controller.signal.aborted) {
          return
        }

        total = response.total

        for (const item of response.items) {

          records.set(item.id, item)
        }

        skip += response.items.length

        if (response.items.length === 0) {
          break
        }

      } while (skip < total)


      if (controller.signal.aborted) {
        return
      }

      const sortedRecords = Array.from(
        records.values()
      ).sort(
        (a, b) =>
          Date.parse(b.created_at) -
          Date.parse(a.created_at)
      )

      setSavedAnalyses(sortedRecords)

      setHistoryTotal(total)

      setHistoryStatus('ready')

    } catch (error) {

      if (controller.signal.aborted) {
        return
      }

      if (
        error instanceof ApiError &&
        error.status === 503 &&
        error.message === 'Persistent history is disabled'
      ) {

        setSavedAnalyses([])

        setHistoryTotal(0)

        setHistoryStatus('disabled')

        setHistoryError(null)

        return
      }

      setHistoryStatus('error')

      setHistoryError(
        describeApiError(error)
      )

    } finally {

      if (
        historyController.current === controller
      ) {
        historyController.current = null
      }
    }

  }, [])


  // ==============================
  // Load History on Startup
  // ==============================

  useEffect(() => {

    void refreshHistory()

    return () => {

      historyController.current?.abort()
    }

  }, [refreshHistory])


  // ==============================
  // Add Completed Analysis
  // ==============================

  const addAnalysis =
    useCallback<AnalysisContextValue['addAnalysis']>(

      (partial) => {

        const record: AnalysisRecord = {

          ...partial,

          id:
            partial.result.analysisId ??
            createId(),

          createdAt: Date.now(),
        }

        setAnalyses((current) => [

          record,

          ...current.filter(
            (item) => item.id !== record.id
          ),
        ])

        if (partial.result.analysisId) {

          void refreshHistory()
        }

        return record
      },

      [refreshHistory]
    )


  // ==============================
  // Get Full Session Analysis
  // ==============================

  const getAnalysis = useCallback(

    (id: string) =>
      analyses.find(
        (item) => item.id === id
      ),

    [analyses]
  )


  // ==============================
  // Delete Analysis
  // ==============================

  const removeAnalysis = useCallback(

    async (id: string) => {

      const sessionRecord = analyses.find(
        (item) => item.id === id
      )

      const savedRecord = savedAnalyses.find(
        (item) => item.id === id
      )

      const persistentId =
        sessionRecord?.result.analysisId ??
        savedRecord?.id

      if (persistentId) {

        // Stop older history requests before deletion.

        historyController.current?.abort()

        try {

          await deleteSavedAnalysis(
            persistentId
          )

        } catch (error) {

          // A record already removed from the server
          // can also be removed from local state.

          if (
            !(error instanceof ApiError) ||
            error.status !== 404
          ) {

            void refreshHistory()

            throw error
          }
        }

        setSavedAnalyses((current) =>
          current.filter(
            (item) => item.id !== persistentId
          )
        )

        setHistoryTotal((current) =>
          Math.max(0, current - 1)
        )
      }

      setAnalyses((current) =>
        current.filter(
          (item) => item.id !== id
        )
      )

      if (persistentId) {

        await refreshHistory()
      }
    },

    [
      analyses,
      savedAnalyses,
      refreshHistory,
    ]
  )


  // ==============================
  // Context Value
  // ==============================

  const value = useMemo<AnalysisContextValue>(

    () => ({

      analyses,

      savedAnalyses,

      historyTotal,

      historyStatus,

      historyError,

      addAnalysis,

      getAnalysis,

      refreshHistory,

      removeAnalysis,
    }),

    [
      analyses,
      savedAnalyses,
      historyTotal,
      historyStatus,
      historyError,
      addAnalysis,
      getAnalysis,
      refreshHistory,
      removeAnalysis,
    ]
  )


  return (

    <AnalysisContext.Provider value={value}>

      {children}

    </AnalysisContext.Provider>
  )
}
