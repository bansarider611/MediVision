import type { ButtonHTMLAttributes, ReactNode } from 'react'
import { Link, type LinkProps } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import { buttonClasses, type ButtonSize, type ButtonVariant } from '@/lib/button-styles'

interface VisualProps {
  variant?: ButtonVariant
  size?: ButtonSize
  /** Show the sliding arrow micro-interaction. */
  arrow?: boolean
  className?: string
  children: ReactNode
}

function Inner({ arrow, children }: Pick<VisualProps, 'arrow' | 'children'>) {
  return (
    <span className="relative z-10 inline-flex items-center gap-2.5">
      {children}
      {arrow && (
        <ArrowRight
          aria-hidden="true"
          className="size-4 transition-transform duration-300 ease-out-expo group-hover:translate-x-1 motion-reduce:transition-none"
        />
      )}
    </span>
  )
}

export function Button({
  variant,
  size,
  arrow,
  className,
  children,
  type = 'button',
  ...rest
}: VisualProps & Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'className' | 'children'>) {
  return (
    <button type={type} className={buttonClasses(variant, size, className)} {...rest}>
      <Inner arrow={arrow}>{children}</Inner>
    </button>
  )
}

export function ButtonLink({
  variant,
  size,
  arrow,
  className,
  children,
  ...rest
}: VisualProps & Omit<LinkProps, 'className' | 'children'>) {
  return (
    <Link className={buttonClasses(variant, size, className)} {...rest}>
      <Inner arrow={arrow}>{children}</Inner>
    </Link>
  )
}
