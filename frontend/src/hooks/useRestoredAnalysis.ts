import { useEffect, useState } from 'react'

import { useAnalyses } from '@/features/analysis/analysis-context'

import {
  ApiError,
  fetchSavedAnalysis,
  fetchSavedResult,
  fetchStoredOriginal,
  describeApiError,
} from '@/services/api'

import type { AnalysisRecord } from '@/types/analysis'


interface RestorationState {
  id: string
  analysis?: AnalysisRecord
  error: string | null
}


export function useRestoredAnalysis(id: string) {

  const { getAnalysis } = useAnalyses()

  const sessionAnalysis = getAnalysis(id)

  const [restored, setRestored] =
    useState<RestorationState | null>(null)


  useEffect(() => {

    if (sessionAnalysis || !id) {
      return
    }

    const controller = new AbortController()

    let objectUrl: string | null = null


    async function restoreAnalysis() {

      try {

        const metadata = await fetchSavedAnalysis(
          id,
          controller.signal
        )

        if (metadata.id !== id) {
          throw new ApiError(
            'invalid-response',
            'Saved analysis ID does not match.'
          )
        }

        if (!metadata.images_available) {

          if (!controller.signal.aborted) {
            setRestored({
              id,
              error:
                'This older analysis contains prediction metadata only. Its original image was not saved.',
            })
          }

          return
        }

        const [result, original] = await Promise.all([

          fetchSavedResult(
            id,
            controller.signal
          ),

          fetchStoredOriginal(
            id,
            controller.signal
          ),

        ])

        if (controller.signal.aborted) {
          return
        }

        objectUrl = URL.createObjectURL(original)

        const analysis: AnalysisRecord = {

          id: metadata.id,

          createdAt: Date.parse(metadata.created_at),

          fileName:
            metadata.file_name ?? 'Saved X-ray',

          fileSize: original.size,

          width: metadata.image_width,

          height: metadata.image_height,

          imageUrl: objectUrl,

          result,

        }

        setRestored({
          id,
          analysis,
          error: null,
        })

      } catch (error) {

        if (controller.signal.aborted) {
          return
        }

        let message = describeApiError(error)

        if (
          error instanceof ApiError &&
          error.status === 404
        ) {
          message =
            'This analysis or its saved images could not be found.'
        }

        setRestored({
          id,
          error: message,
        })
      }
    }

    void restoreAnalysis()

    return () => {

      controller.abort()

      if (objectUrl) {
        URL.revokeObjectURL(objectUrl)
      }
    }

  }, [id, sessionAnalysis])


  if (sessionAnalysis) {
    return {
      analysis: sessionAnalysis,
      loading: false,
      error: null,
    }
  }


  if (!id) {
    return {
      analysis: undefined,
      loading: false,
      error: 'No analysis ID was provided.',
    }
  }


  if (!restored || restored.id !== id) {
    return {
      analysis: undefined,
      loading: true,
      error: null,
    }
  }


  return {
    analysis: restored.analysis,
    loading: false,
    error: restored.error,
  }
}