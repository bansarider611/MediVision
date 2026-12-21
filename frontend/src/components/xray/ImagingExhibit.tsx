import { useEffect, useRef, useState, type PointerEvent } from 'react'
import { Box, RotateCw } from 'lucide-react'
import { useReducedMotion } from 'motion/react'

/** AI-generated anatomy illustration in a perspective exhibit. Not a 3D reconstruction or model output. */
export function ImagingExhibit() {
  const stage = useRef<HTMLDivElement>(null)
  const [angled, setAngled] = useState(true)
  const [scan, setScan] = useState(0)
  const reduce = useReducedMotion()

  useEffect(() => {
    const element = stage.current
    if (!element) return
    if (reduce) {
      element.style.setProperty('--exhibit-spread', '0')
      return
    }
    let frame = 0
    const update = () => {
      frame = 0
      const rect = element.getBoundingClientRect()
      const progress = Math.max(0, Math.min(1, -rect.top / Math.max(1, rect.height)))
      element.style.setProperty('--exhibit-spread', progress.toFixed(3))
    }
    const schedule = () => {
      if (!frame) frame = window.requestAnimationFrame(update)
    }
    schedule()
    window.addEventListener('scroll', schedule, { passive: true })
    window.addEventListener('resize', schedule)
    return () => {
      window.removeEventListener('scroll', schedule)
      window.removeEventListener('resize', schedule)
      if (frame) window.cancelAnimationFrame(frame)
    }
  }, [reduce])

  function move(event: PointerEvent<HTMLDivElement>) {
    if (reduce || !angled || event.pointerType !== 'mouse' || !stage.current) return
    const rect = stage.current.getBoundingClientRect()
    const x = Math.max(-1, Math.min(1, (event.clientX - rect.left) / rect.width * 2 - 1))
    const y = Math.max(-1, Math.min(1, (event.clientY - rect.top) / rect.height * 2 - 1))
    stage.current.style.setProperty('--pointer-x', `${x * 10}deg`)
    stage.current.style.setProperty('--pointer-y', `${-y * 7}deg`)
    stage.current.style.setProperty('--glint-x', `${(x + 1) * 50}%`)
  }
  function reset() {
    stage.current?.style.setProperty('--pointer-x', '0deg')
    stage.current?.style.setProperty('--pointer-y', '0deg')
    stage.current?.style.setProperty('--glint-x', '50%')
  }

  return (
    <figure className="exhibit-entrance min-w-0">
      <div ref={stage} className="exhibit-stage" onPointerMove={move} onPointerLeave={reset}>
        <div className="exhibit-ambient" aria-hidden="true" />
        <div className="exhibit-scene">
          <div className="exhibit-rig" data-angled={angled && !reduce}>
            <div className="exhibit-film">
              <picture className="exhibit-picture">
                <source media="(max-width: 600px)" srcSet="/images/medivision-anatomy-small.webp" width={560} height={700} />
                <img src="/images/medivision-anatomy.webp" alt="Decorative 3D-style illustration of ivory chest anatomy and rose-colored lungs with translucent glass imaging layers" width={1000} height={1250} fetchPriority="high" decoding="async" draggable={false} className="exhibit-image" />
              </picture>
              <div className="exhibit-film-shade" aria-hidden="true" />
              <div key={scan} className="exhibit-scanning-beam" aria-hidden="true" />
              <div className="exhibit-glint" aria-hidden="true" />
            </div>
            <div className="exhibit-depth exhibit-depth-back" aria-hidden="true" />
            <div className="exhibit-depth exhibit-depth-mid" aria-hidden="true" />
          </div>
        </div>
        <div className="exhibit-film-top" aria-hidden="true"><span className="exhibit-status-dot" /> MediVision / imaging study</div>
        <div className="exhibit-film-caption">AI-generated illustration · not a clinical radiograph</div>
      </div>
      <figcaption className="mt-3 flex flex-wrap items-center justify-between gap-x-3 gap-y-1 text-xs text-ink-soft">
        <span>{reduce ? 'Static artwork · reduced motion enabled' : <><span className="exhibit-pointer-hint">Move your pointer to explore the perspective.</span><span className="exhibit-touch-hint">Try the perspective control below.</span></>}</span>
        <div className="flex flex-wrap items-center gap-2">
          {!reduce && <button type="button" onClick={() => { reset(); setAngled(v => !v) }} className="exhibit-control" aria-label={angled ? 'Flat view' : 'Tilt view'}>
            <Box size={14} aria-hidden="true" /> {angled ? 'Flat view' : 'Tilt view'}
          </button>}
          <button type="button" disabled={Boolean(reduce)} onClick={() => setScan(n => n + 1)} className="exhibit-control">
            <RotateCw size={14} aria-hidden="true" /> Replay scan
          </button>
        </div>
      </figcaption>
    </figure>
  )
}
