import { cn } from '@/lib/cn'

export type ButtonVariant = 'primary' | 'secondary' | 'light' | 'outlineLight' | 'ghost'
export type ButtonSize = 'sm' | 'md' | 'lg'

const base =
  'group relative inline-flex select-none items-center justify-center overflow-hidden rounded-sm font-medium ' +
  'whitespace-nowrap transition-colors duration-300 disabled:pointer-events-none disabled:opacity-50 ' +
  // fill sweep
  'before:absolute before:inset-0 before:-translate-x-full before:transition-transform before:duration-500 ' +
  'before:ease-out-expo hover:before:translate-x-0 focus-visible:before:translate-x-0 motion-reduce:before:transition-none'

const variants: Record<ButtonVariant, string> = {
  primary: 'bg-abyss text-porcelain before:bg-teal-ink',
  secondary: 'border border-abyss/35 text-abyss before:bg-abyss hover:text-porcelain focus-visible:text-porcelain',
  light: 'bg-porcelain text-abyss before:bg-sage',
  outlineLight:
    'border border-porcelain/45 text-porcelain before:bg-porcelain hover:text-abyss focus-visible:text-abyss',
  ghost: 'text-abyss before:bg-sage/60',
}

const sizes: Record<ButtonSize, string> = {
  sm: 'h-11 px-5 text-sm',
  md: 'h-12 px-6 text-[0.9375rem]',
  lg: 'h-14 px-8 text-base',
}

export function buttonClasses(
  variant: ButtonVariant = 'primary',
  size: ButtonSize = 'md',
  className?: string,
) {
  return cn(base, variants[variant], sizes[size], className)
}
