import { Suspense } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import { motion, useReducedMotion } from 'motion/react'
import { PublicHeader } from '@/components/layout/PublicHeader'
import { Footer } from '@/components/layout/Footer'
import { ScrollToTop } from '@/components/layout/ScrollToTop'

export function PublicLayout() {
  const { pathname } = useLocation()
  const reduce = useReducedMotion()

  return (
    <>
      <ScrollToTop />
      <a
        href="#main"
        className="fixed left-4 top-4 z-[60] -translate-y-24 bg-abyss px-4 py-3 text-sm font-medium text-porcelain focus:translate-y-0"
      >
        Skip to content
      </a>
      <PublicHeader />
      <motion.main
        id="main" tabIndex={-1}
        key={pathname}
        initial={reduce ? false : { opacity: 0.72, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.38, ease: [0.16, 1, 0.3, 1] }}
      >
        <Suspense fallback={<div className="min-h-[60vh]" aria-busy="true" />}>
          <Outlet />
        </Suspense>
      </motion.main>
      <Footer />
    </>
  )
}
