import { Link, NavLink } from 'react-router-dom'
import { BookOpen, History, LayoutDashboard, Upload, X } from 'lucide-react'
import { Logo } from '@/components/brand/Logo'
import { Disclaimer } from '@/components/ui/Disclaimer'
import { cn } from '@/lib/cn'

const items = [
  { to: '/app/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/app/analyze', label: 'New analysis', icon: Upload },
  { to: '/app/history', label: 'Session history', icon: History },
  { to: '/model', label: 'Model information', icon: BookOpen },
]

export function WorkspaceSidebar({ onNavigate, onClose }: { onNavigate?: () => void; onClose?: () => void }) {
  return (
    <div data-surface="dark" className="flex h-full flex-col overflow-y-auto bg-abyss text-porcelain">
      <div className="flex h-[4.5rem] items-center justify-between px-6">
        <Link to="/" aria-label="MediVision — home" onClick={onNavigate}>
          <Logo tone="light" />
        </Link>
        {onClose && (
          <button type="button" onClick={onClose} aria-label="Close navigation" className="-mr-2 grid size-11 place-items-center">
            <X aria-hidden="true" className="size-6" />
          </button>
        )}
      </div>

      <nav aria-label="Workspace" className="mt-4 flex-1 px-3">
        <ul className="space-y-1">
          {items.map(({ to, label, icon: Icon }) => (
            <li key={to}>
              <NavLink
                to={to}
                onClick={onNavigate}
                className={({ isActive }) =>
                  cn(
                    'relative flex min-h-11 items-center gap-3 rounded-sm px-3 text-[0.9375rem] font-medium transition-colors',
                    isActive ? 'bg-porcelain/10 text-porcelain' : 'text-sage hover:bg-porcelain/5 hover:text-porcelain',
                  )
                }
              >
                {({ isActive }) => (
                  <>
                    <span
                      aria-hidden="true"
                      className={cn('absolute inset-y-2 left-0 w-0.5 bg-sand transition-opacity', isActive ? 'opacity-100' : 'opacity-0')}
                    />
                    <Icon aria-hidden="true" className="size-[1.125rem]" strokeWidth={1.75} />
                    {label}
                  </>
                )}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      <div className="space-y-4 border-t border-porcelain/12 p-6">
        <Disclaimer tone="dark" />
        <Link to="/" onClick={onNavigate} className="inline-flex min-h-11 items-center text-[0.8125rem] text-sage underline decoration-sand underline-offset-4 hover:text-porcelain">
          Exit to website
        </Link>
      </div>
    </div>
  )
}
