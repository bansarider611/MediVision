import { useCallback, useEffect, useState } from 'react'
import { checkHealth } from '@/services/api'
import { apiConfig, isApiConfigured } from '@/lib/config'
import type { BackendStatus } from '@/types/analysis'

function initialStatus(): BackendStatus {
  if (!isApiConfigured) return 'not-configured'
  return apiConfig.healthPath ? 'checking' : 'unchecked'
}

export function useBackendStatus() {
  const [status, setStatus] = useState<BackendStatus>(initialStatus)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    if (!isApiConfigured || !apiConfig.healthPath) return
    const controller = new AbortController()
    checkHealth(controller.signal)
      .then(setStatus)
      .catch(() => {
        /* aborted on unmount */
      })
    return () => controller.abort()
  }, [attempt])

  const recheck = useCallback(() => {
    if (!isApiConfigured || !apiConfig.healthPath) return
    setStatus('checking')
    setAttempt((n) => n + 1)
  }, [])

  return { status, recheck }
}

export const backendStatusLabel: Record<BackendStatus, string> = {
  'not-configured': 'Unavailable',
  unchecked: 'Not verified',
  checking: 'Checking…',
  online: 'Connected',
  offline: 'Unavailable',
}
