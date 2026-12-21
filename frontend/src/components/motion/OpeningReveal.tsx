import { useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { Logo } from '@/components/brand/Logo'

const key = 'medivision-v3-opening'
/** Decorative, non-intercepting reveal; never waits on fonts, network or images. */
export function OpeningReveal() {
  const { hash } = useLocation()
  const [show, setShow] = useState(() => {
    if (hash || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return false
    try { return sessionStorage.getItem(key) !== '1' } catch { return true }
  })
  useEffect(() => {
    if (!show) return
    const timer = window.setTimeout(() => {
      setShow(false)
      try { sessionStorage.setItem(key, '1') } catch { /* optional preference */ }
    }, 1200)
    const skip = () => setShow(false)
    window.addEventListener('keydown', skip, { once: true })
    return () => { window.clearTimeout(timer); window.removeEventListener('keydown', skip) }
  }, [show])
  if (!show) return null
  return <div aria-hidden="true" className="opening-curtain">
    <div className="opening-wordmark"><Logo tone="light" wordmarkClassName="text-3xl" /><div className="opening-rule" /></div>
  </div>
}
