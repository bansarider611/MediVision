import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { motion, useReducedMotion } from 'motion/react'
import { Menu, X } from 'lucide-react'
import { Logo } from '@/components/brand/Logo'
import { Drawer } from '@/components/ui/Drawer'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { ButtonLink } from '@/components/ui/Button'
import { cn } from '@/lib/cn'

const navItems = [
  { label: 'Platform', to: '/about', path: '/about', hash: '' },
  { label: 'How it works', to: '/#how-it-works', path: '/', hash: '#how-it-works' },
  { label: 'Model & limitations', to: '/model', path: '/model', hash: '' },
]

export function PublicHeader() {
  const { pathname, hash } = useLocation()
  const [scrolled, setScrolled] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)
  const reduce = useReducedMotion()

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  // Close the menu whenever navigation happens.
  useEffect(() => {
    setMenuOpen(false)
  }, [pathname, hash])

  const isActive = (item: (typeof navItems)[number]) =>
    pathname === item.path && (item.hash ? hash === item.hash : true)

  return (
    <header
      className={cn(
        'sticky top-0 z-40 border-b transition-colors duration-300',
        scrolled ? 'border-abyss/10 bg-porcelain/95 backdrop-blur-sm' : 'border-transparent bg-porcelain',
      )}
    >
      <div className="shell flex h-[4.5rem] items-center justify-between gap-6">
        <Link to="/" aria-label="MediVision — home" className="-m-2 p-2">
          <Logo />
        </Link>

        <nav aria-label="Primary" className="hidden items-center gap-5 xl:gap-9 lg:flex">
          {navItems.map((item) => {
            const active = isActive(item)
            return (
              <Link
                key={item.label}
                to={item.to}
                aria-current={active ? 'page' : undefined}
                className={cn(
                  'group relative py-2 text-[0.9375rem] font-medium transition-colors',
                  active ? 'text-teal-ink' : 'text-abyss hover:text-teal-ink',
                )}
              >
                {item.label}
                <span
                  aria-hidden="true"
                  className={cn(
                    'absolute inset-x-0 -bottom-0.5 h-px origin-left bg-sand transition-transform duration-500 ease-out-expo motion-reduce:transition-none',
                    active ? 'scale-x-100' : 'scale-x-0 group-hover:scale-x-100',
                  )}
                />
              </Link>
            )
          })}
        </nav>

        <div className="flex items-center gap-3">
          <Link
            to="/app/dashboard"
            className="hidden h-11 items-center px-3 text-[0.9375rem] font-medium text-abyss transition-colors hover:text-teal-ink lg:inline-flex"
          >
            Workspace
          </Link>
          <ButtonLink to="/app/analyze" size="sm" arrow className="hidden sm:inline-flex">
            Begin analysis
          </ButtonLink>
          <button
            type="button"
            onClick={() => setMenuOpen(true)}
            aria-label="Open menu"
            aria-haspopup="dialog"
            aria-expanded={menuOpen}
            className="grid size-11 place-items-center text-abyss lg:hidden"
          >
            <Menu aria-hidden="true" className="size-6" />
          </button>
        </div>
      </div>

      <Drawer open={menuOpen} onClose={() => setMenuOpen(false)} label="Site menu">
        <div className="flex items-center justify-between px-6 pt-5">
          <Logo tone="light" />
          <button
            type="button"
            onClick={() => setMenuOpen(false)}
            aria-label="Close menu"
            className="-mr-2 grid size-11 place-items-center text-porcelain"
          >
            <X aria-hidden="true" className="size-6" />
          </button>
        </div>
        <motion.nav
          aria-label="Mobile"
          className="mt-10 flex flex-col px-6"
          initial="shown"
          animate="shown"
          variants={{ shown: { transition: { staggerChildren: reduce ? 0 : 0.07, delayChildren: 0.15 } } }}
        >
          {[...navItems, { label: 'Workspace', to: '/app/dashboard', path: '/app/dashboard', hash: '' }].map((item) => (
            <motion.div
              key={item.label}
              variants={{ hidden: { opacity: 0, y: reduce ? 0 : 16 }, shown: { opacity: 1, y: 0 } }}
              transition={{ duration: reduce ? 0 : 0.5, ease: [0.16, 1, 0.3, 1] }}
            >
              <Link
                to={item.to}
                onClick={() => setMenuOpen(false)}
                className="flex min-h-14 items-center justify-between border-b border-porcelain/15 font-display text-2xl font-medium tracking-tight"
              >
                {item.label}
              </Link>
            </motion.div>
          ))}
        </motion.nav>
        <div className="mt-auto space-y-5 px-6 pb-8">
          <ButtonLink to="/app/analyze" variant="light" size="lg" arrow className="w-full" onClick={() => setMenuOpen(false)}>
            Begin analysis
          </ButtonLink>
          <Disclaimer tone="dark" />
        </div>
      </Drawer>
    </header>
  )
}
