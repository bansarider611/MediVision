import { Suspense, useCallback, useState } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import { motion, useReducedMotion } from 'motion/react'
import { Menu } from 'lucide-react'
import { Drawer } from '@/components/ui/Drawer'
import { ScrollToTop } from '@/components/layout/ScrollToTop'
import { WorkspaceSidebar } from '@/components/layout/WorkspaceSidebar'

export function WorkspaceLayout() {
  const { pathname } = useLocation()
  const reduce = useReducedMotion()
  const [navOpen, setNavOpen] = useState(false)
  const close = useCallback(() => setNavOpen(false), [])

  return (
    <div className="min-h-svh lg:grid lg:grid-cols-[16rem_minmax(0,1fr)]">
      <ScrollToTop />
      <a
        href="#main"
        className="fixed left-4 top-4 z-[60] -translate-y-24 bg-abyss px-4 py-3 text-sm font-medium text-porcelain focus:translate-y-0"
      >
        Skip to content
      </a>

      <aside className="sticky top-0 hidden h-svh lg:block">
        <WorkspaceSidebar />
      </aside>

      <div className="flex min-w-0 flex-col">
        <div className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-abyss/10 bg-porcelain/95 px-4 backdrop-blur-sm sm:px-8">
          <button
            type="button"
            onClick={() => setNavOpen(true)}
            aria-label="Open navigation"
            aria-haspopup="dialog"
            aria-expanded={navOpen}
            className="-ml-2 grid size-11 place-items-center text-abyss lg:hidden"
          >
            <Menu aria-hidden="true" className="size-6" />
          </button>
          <p className="text-[0.8125rem] text-ink-soft">
            <span className="font-medium text-abyss">Demo workspace</span> · no sign-in required
          </p>
        </div>

        <motion.main
          id="main" tabIndex={-1}
          key={pathname}
          initial={reduce ? false : { opacity: 0.72, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.38, ease: [0.16, 1, 0.3, 1] }}
          className="px-4 py-8 sm:px-8 lg:py-12 xl:px-12"
        >
          <div className="mx-auto max-w-6xl">
            <Suspense fallback={<div className="min-h-[50vh]" aria-busy="true" />}>
              <Outlet />
            </Suspense>
          </div>
        </motion.main>
      </div>

      <Drawer open={navOpen} onClose={close} label="Workspace navigation" side="left" className="w-[min(20rem,86vw)]">
        <WorkspaceSidebar onNavigate={close} onClose={close} />
      </Drawer>
    </div>
  )
}
