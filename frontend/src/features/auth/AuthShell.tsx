import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { Info } from 'lucide-react'
import { Logo } from '@/components/brand/Logo'

interface AuthShellProps {
  title: string
  intro: string
  children: ReactNode
  footer: ReactNode
}

/** Split layout shared by the demo sign-in and registration pages. */
export function AuthShell({ title, intro, children, footer }: AuthShellProps) {
  return (
    <div className="grid min-h-svh lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
      <aside
        data-surface="dark"
        className="texture-grain relative hidden overflow-hidden bg-abyss text-porcelain lg:block"
      >
        <img src="/images/medivision-anatomy.webp" alt="" className="absolute inset-0 size-full object-contain opacity-80" /><div className="hero-plate-shade absolute inset-0" aria-hidden="true" />
        <div className="relative flex h-full flex-col justify-between p-10">
          <Link to="/" aria-label="MediVision — home">
            <Logo tone="light" />
          </Link>
          <div>
            <p className="font-serif text-4xl italic leading-tight">See what the model sees.</p>
            <p className="mt-4 max-w-xs text-[0.8125rem] leading-5 text-sage">
              AI-generated artwork — not a clinical radiograph.
            </p>
          </div>
        </div>
      </aside>

      <main id="main" className="flex flex-col px-6 py-8 sm:px-12 lg:px-16">
        <div className="lg:hidden">
          <Link to="/" aria-label="MediVision — home" className="inline-block py-2">
            <Logo />
          </Link>
        </div>
        <div className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center py-10">
          <h1 className="font-display text-[clamp(2rem,4vw,2.75rem)] font-semibold tracking-tight text-abyss">
            {title}
          </h1>
          <p className="mt-3 text-[0.9375rem] leading-relaxed text-ink-soft">{intro}</p>

          <p className="mt-6 flex items-start gap-2.5 border border-abyss/15 bg-white p-4 text-[0.8125rem] leading-5 text-abyss">
            <Info aria-hidden="true" className="mt-0.5 size-4 shrink-0 text-teal-ink" />
            <span>
              <strong className="font-semibold">Demo only.</strong> No account or sign-in required. Use only de-identified educational images.
            </span>
          </p>

          <div className="mt-8">{children}</div>
          <div className="mt-8 border-t border-abyss/12 pt-6 text-[0.9375rem] text-ink-soft">{footer}</div>
        </div>
      </main>
    </div>
  )
}
