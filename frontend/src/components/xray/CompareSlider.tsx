import { useRef, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from 'react'
import { ChevronsLeftRight } from 'lucide-react'
import { cn } from '@/lib/cn'

const LOUPE_SIZE = 128
const LOUPE_ZOOM = 2.4

interface CompareSliderProps {
  /** Both layers must fill their container (h-full w-full). */
  before: ReactNode
  after: ReactNode
  beforeLabel: string
  afterLabel: string
  /** Accessible name of the slider control. */
  label: string
  value: number
  onValueChange: (value: number) => void
  /** Pointer-only magnifier; the slider itself stays fully keyboard operable. */
  loupe?: boolean
  className?: string
}

const clamp = (n: number) => Math.min(100, Math.max(0, n))

export function CompareSlider({
  before,
  after,
  beforeLabel,
  afterLabel,
  label,
  value,
  onValueChange,
  loupe = false,
  className,
}: CompareSliderProps) {
  const rootRef = useRef<HTMLDivElement>(null)
  const [dragging, setDragging] = useState(false)
  const [point, setPoint] = useState<{ x: number; y: number; w: number; h: number } | null>(null)

  const updateFromClientX = (clientX: number) => {
    const rect = rootRef.current?.getBoundingClientRect()
    if (!rect || rect.width === 0) return
    onValueChange(clamp(((clientX - rect.left) / rect.width) * 100))
  }

  const onPointerDown = (event: PointerEvent<HTMLDivElement>) => {
    if (event.pointerType === 'mouse' && event.button !== 0) return
    event.currentTarget.setPointerCapture(event.pointerId)
    setDragging(true)
    event.currentTarget.querySelector<HTMLElement>('[role="slider"]')?.focus({ preventScroll: true })
    updateFromClientX(event.clientX)
  }

  const onPointerMove = (event: PointerEvent<HTMLDivElement>) => {
    if (dragging) updateFromClientX(event.clientX)
    if (loupe && event.pointerType === 'mouse') {
      const rect = rootRef.current?.getBoundingClientRect()
      if (rect) {
        setPoint({ x: event.clientX - rect.left, y: event.clientY - rect.top, w: rect.width, h: rect.height })
      }
    }
  }

  const onKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    const step = event.shiftKey ? 10 : 2
    let next: number | null = null
    switch (event.key) {
      case 'ArrowLeft':
      case 'ArrowDown':
        next = value - step
        break
      case 'ArrowRight':
      case 'ArrowUp':
        next = value + step
        break
      case 'PageDown':
        next = value - 10
        break
      case 'PageUp':
        next = value + 10
        break
      case 'Home':
        next = 0
        break
      case 'End':
        next = 100
        break
    }
    if (next !== null) {
      event.preventDefault()
      onValueChange(clamp(next))
    }
  }

  const rounded = Math.round(value)
  const clip = `inset(0 0 0 ${value}%)`

  return (
    <div
      ref={rootRef}
      data-surface="dark"
      className={cn(
        'relative touch-pan-y select-none overflow-hidden imaging-surface',
        loupe ? 'cursor-crosshair' : 'cursor-ew-resize',
        className,
      )}
      onPointerDown={onPointerDown}
      onPointerMove={onPointerMove}
      onPointerUp={() => setDragging(false)}
      onPointerCancel={() => setDragging(false)}
      onLostPointerCapture={() => setDragging(false)}
      onPointerLeave={() => setPoint(null)}
    >
      <div className="absolute inset-0">{before}</div>
      <div
        className={cn(
          'absolute inset-0',
          !dragging && 'transition-[clip-path] duration-150 ease-out motion-reduce:transition-none',
        )}
        style={{ clipPath: clip }}
      >
        {after}
      </div>

      <span className="pointer-events-none absolute left-3 top-3 bg-abyss/85 px-2.5 py-1 text-[0.6875rem] font-medium uppercase tracking-[0.12em] text-porcelain">
        {beforeLabel}
      </span>
      <span className="pointer-events-none absolute right-3 top-3 bg-abyss/85 px-2.5 py-1 text-[0.6875rem] font-medium uppercase tracking-[0.12em] text-porcelain">
        {afterLabel}
      </span>

      <div
        role="slider"
        tabIndex={0}
        aria-label={label}
        aria-orientation="horizontal"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={rounded}
        aria-valuetext={`${beforeLabel} ${rounded}%, ${afterLabel} ${100 - rounded}%`}
        onKeyDown={onKeyDown}
        className={cn(
          'absolute inset-y-0 flex w-11 -translate-x-1/2 items-center justify-center',
          !dragging && 'transition-[left] duration-150 ease-out motion-reduce:transition-none',
        )}
        style={{ left: `${value}%` }}
      >
        <span aria-hidden="true" className="absolute inset-y-0 left-1/2 w-px bg-sand" />
        <span
          aria-hidden="true"
          className="relative grid size-11 place-items-center rounded-full border border-sand bg-abyss text-porcelain shadow-lg"
        >
          <ChevronsLeftRight className="size-4" />
        </span>
      </div>

      {loupe && point && (
        <div
          aria-hidden="true"
          className="pointer-events-none absolute z-20 overflow-hidden rounded-full border border-sand bg-abyss shadow-2xl"
          style={{ width: LOUPE_SIZE, height: LOUPE_SIZE, left: point.x - LOUPE_SIZE / 2, top: point.y - LOUPE_SIZE / 2 }}
        >
          <div
            className="absolute"
            style={{
              width: point.w * LOUPE_ZOOM,
              height: point.h * LOUPE_ZOOM,
              left: LOUPE_SIZE / 2 - point.x * LOUPE_ZOOM,
              top: LOUPE_SIZE / 2 - point.y * LOUPE_ZOOM,
            }}
          >
            <div className="absolute inset-0">{before}</div>
            <div className="absolute inset-0" style={{ clipPath: clip }}>
              {after}
            </div>
          </div>
          <span className="absolute left-1/2 top-1/2 size-1.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-sand" />
        </div>
      )}
    </div>
  )
}
