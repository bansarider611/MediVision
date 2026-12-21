import { Link } from 'react-router-dom'
import { Logo } from '@/components/brand/Logo'
import { Disclaimer } from '@/components/ui/Disclaimer'

const columns = [
  { title: 'Explore', links: [
    { label: 'About the platform', to: '/about' },
    { label: 'How it works', to: '/#how-it-works' },
    { label: 'Model & limitations', to: '/model' },
  ] },
  { title: 'Workspace', links: [
    { label: 'Begin analysis', to: '/app/analyze' },
    { label: 'Dashboard', to: '/app/dashboard' },
    { label: 'Session history', to: '/app/history' },
  ] },
]

export function Footer() {
  return <footer className="border-t border-abyss/12 bg-porcelain">
    <div className="shell grid gap-9 py-12 md:grid-cols-12">
      <div className="md:col-span-6">
        <Logo />
        <p className="mt-4 max-w-sm font-serif text-2xl italic text-abyss">See what the model sees.</p>
        <Disclaimer className="mt-5 max-w-sm" />
      </div>
      <div className="grid grid-cols-2 gap-6 md:col-span-6">
        {columns.map(column => <nav key={column.title} aria-label={column.title}>
          <h2 className="text-xs font-semibold uppercase tracking-[.14em] text-teal-ink">{column.title}</h2>
          <ul className="mt-3">{column.links.map(link => <li key={link.to}><Link to={link.to} className="inline-flex min-h-11 items-center text-sm text-abyss hover:underline underline-offset-4">{link.label}</Link></li>)}</ul>
        </nav>)}
      </div>
      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-abyss/12 pt-5 text-xs text-ink-soft md:col-span-12">
        <p>© {new Date().getFullYear()} MediVision · Educational portfolio project</p>
        <Link to="/privacy" className="inline-flex min-h-11 items-center font-medium text-teal-ink underline underline-offset-4">Privacy & visual credits</Link>
      </div>
    </div>
  </footer>
}
