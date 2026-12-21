import { useCallback, useMemo, useState, type ReactNode } from 'react'
import { useLocation } from 'react-router-dom'
import { IntroContext } from './intro-context'

const STORAGE_KEY = 'medivision:intro-seen'

function decideShouldPlay(pathname: string) {
  if (pathname !== '/') return false
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return false
  try {
    return sessionStorage.getItem(STORAGE_KEY) !== '1'
  } catch {
    return true
  }
}

/** Plays the opening reveal once per browser session, on the landing page only. */
export function IntroProvider({ children }: { children: ReactNode }) {
  const { pathname } = useLocation()
  const [shouldPlay] = useState(() => decideShouldPlay(pathname))
  const [introDone, setIntroDone] = useState(!shouldPlay)

  const finish = useCallback(() => {
    try {
      sessionStorage.setItem(STORAGE_KEY, '1')
    } catch {
      /* storage unavailable — the intro may replay, which is harmless */
    }
    setIntroDone(true)
  }, [])

  const value = useMemo(() => ({ introDone, shouldPlay, finish }), [introDone, shouldPlay, finish])
  return <IntroContext.Provider value={value}>{children}</IntroContext.Provider>
}
