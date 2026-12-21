import { useRef, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { useFocusTrap } from '@/hooks/useFocusTrap'
import { cn } from '@/lib/cn'

interface DrawerProps {
  open: boolean
  onClose: () => void
  label: string
  side?: 'right' | 'left'
  id?: string
  className?: string
  children: ReactNode
}

function Panel({ onClose, label, side, id, className, children }: Omit<DrawerProps, 'open'>) {
  const ref = useRef<HTMLDivElement>(null)
  const reduce = useReducedMotion()
  useFocusTrap(ref, true, onClose)
  const offset = side === 'left' ? '-100%' : '100%'
  const transition = reduce ? { duration: 0 } : { duration: 0.5, ease: [0.16, 1, 0.3, 1] as const }

  return (
    <div className="fixed inset-0 z-50">
      <motion.div
        aria-hidden="true"
        className="absolute inset-0 bg-abyss/55"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        transition={transition}
        onClick={onClose}
      />
      <motion.div
        ref={ref}
        id={id}
        role="dialog"
        aria-modal="true"
        aria-label={label}
        data-surface="dark"
        className={cn(
          'absolute inset-y-0 flex w-[min(24rem,88vw)] flex-col overflow-y-auto bg-abyss text-porcelain shadow-2xl',
          side === 'left' ? 'left-0' : 'right-0',
          className,
        )}
        initial={{ x: offset }}
        animate={{ x: 0 }}
        exit={{ x: offset }}
        transition={transition}
      >
        {children}
      </motion.div>
    </div>
  )
}

/** Accessible modal panel: focus trap, Escape, scroll lock, focus restore, animated entrance/exit. */
export function Drawer({ open, side = 'right', ...rest }: DrawerProps) {
  return createPortal(
    <AnimatePresence>{open && <Panel key="drawer" side={side} {...rest} />}</AnimatePresence>,
    document.body,
  )
}
