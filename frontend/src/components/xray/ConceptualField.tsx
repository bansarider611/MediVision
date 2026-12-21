import { useId } from 'react'

/**
 * Abstract, non-medical graphic used only for the conceptual Grad-CAM
 * demonstration. `heat` adds an illustrative attention overlay. Neither
 * variant depicts anatomy or a model result.
 */
export function ConceptualField({ variant }: { variant: 'base' | 'heat' }) {
  const uid = useId().replace(/:/g, '')
  const orbs = [
    { cx: 300, cy: 200, r: 58 },
    { cx: 468, cy: 322, r: 42 },
    { cx: 196, cy: 330, r: 36 },
  ]

  return (
    <svg
      viewBox="0 0 640 480"
      preserveAspectRatio="xMidYMid slice"
      className="h-full w-full"
      aria-hidden="true"
      focusable="false"
    >
      <defs>
        <radialGradient id={`${uid}-glow`} cx="50%" cy="44%" r="72%">
          <stop offset="0" stopColor="#cbd9d6" stopOpacity="0.2" />
          <stop offset="1" stopColor="#cbd9d6" stopOpacity="0" />
        </radialGradient>
        <pattern id={`${uid}-dots`} width="24" height="24" patternUnits="userSpaceOnUse">
          <circle cx="12" cy="12" r="1" fill="#cbd9d6" fillOpacity="0.24" />
        </pattern>
        <filter id={`${uid}-blur`} x="-60%" y="-60%" width="220%" height="220%">
          <feGaussianBlur stdDeviation="22" />
        </filter>
      </defs>

      <rect width="640" height="480" fill="#192b35" />
      <rect width="640" height="480" fill={`url(#${uid}-dots)`} />
      <rect width="640" height="480" fill={`url(#${uid}-glow)`} />

      <g fill="none" stroke="#cbd9d6">
        <circle cx="320" cy="240" r="90" opacity="0.14" />
        <circle cx="320" cy="240" r="160" opacity="0.12" />
        <circle cx="320" cy="240" r="230" opacity="0.1" />
        <path d={`M ${orbs[0].cx} ${orbs[0].cy} L ${orbs[1].cx} ${orbs[1].cy} L ${orbs[2].cx} ${orbs[2].cy} Z`} opacity="0.22" />
      </g>
      {orbs.map((orb) => (
        <circle key={`${orb.cx}-${orb.cy}`} cx={orb.cx} cy={orb.cy} r={orb.r} fill="#cbd9d6" fillOpacity="0.07" stroke="#cbd9d6" strokeOpacity="0.55" />
      ))}

      {variant === 'heat' && (
        <g filter={`url(#${uid}-blur)`}>
          <circle cx="306" cy="206" r="84" fill="#b5664a" fillOpacity="0.85" />
          <circle cx="306" cy="206" r="130" fill="#c4ab94" fillOpacity="0.35" />
          <circle cx="452" cy="318" r="52" fill="#b5664a" fillOpacity="0.55" />
          <circle cx="226" cy="352" r="40" fill="#c4ab94" fillOpacity="0.45" />
        </g>
      )}
    </svg>
  )
}
