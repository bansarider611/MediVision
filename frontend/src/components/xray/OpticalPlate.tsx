import { useId } from 'react'

/**
 * Conceptual optical artwork — drawn in code. It contains no anatomy, no
 * patient data and no model output. Always label it as conceptual where shown.
 */
export function OpticalPlate({ className }: { className?: string }) {
  const uid = useId().replace(/:/g, '')
  const ticks = Array.from({ length: 120 }, (_, i) => i)
  const spokes = Array.from({ length: 24 }, (_, i) => i)

  return (
    <svg
      viewBox="0 0 600 640"
      preserveAspectRatio="xMidYMid slice"
      className={className}
      aria-hidden="true"
      focusable="false"
    >
      <defs>
        <radialGradient id={`${uid}-light`} cx="50%" cy="46%" r="62%">
          <stop offset="0" stopColor="#cbd9d6" stopOpacity="0.28" />
          <stop offset="0.55" stopColor="#547c83" stopOpacity="0.1" />
          <stop offset="1" stopColor="#192b35" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`${uid}-scan`} x1="0" x2="1">
          <stop offset="0" stopColor="#c4ab94" stopOpacity="0" />
          <stop offset="0.5" stopColor="#c4ab94" stopOpacity="1" />
          <stop offset="1" stopColor="#c4ab94" stopOpacity="0" />
        </linearGradient>
        <linearGradient id={`${uid}-trail`} x1="0" y1="1" x2="0" y2="0">
          <stop offset="0" stopColor="#c4ab94" stopOpacity="0.14" />
          <stop offset="1" stopColor="#c4ab94" stopOpacity="0" />
        </linearGradient>
        <clipPath id={`${uid}-clip`}>
          <circle cx="300" cy="300" r="238" />
        </clipPath>
      </defs>

      <rect width="600" height="640" fill="#192b35" />
      <rect width="600" height="640" fill={`url(#${uid}-light)`} />

      {/* measurement ticks */}
      <g stroke="#cbd9d6" strokeLinecap="butt">
        {ticks.map((i) => {
          const angle = (i / ticks.length) * Math.PI * 2
          const major = i % 10 === 0
          const inner = major ? 242 : 250
          const cos = Math.cos(angle)
          const sin = Math.sin(angle)
          return (
            <line
              key={i}
              x1={300 + cos * inner}
              y1={300 + sin * inner}
              x2={300 + cos * 262}
              y2={300 + sin * 262}
              strokeWidth={major ? 1.25 : 0.75}
              opacity={major ? 0.7 : 0.35}
            />
          )
        })}
      </g>

      {/* concentric lens rings */}
      <g fill="none" stroke="#cbd9d6">
        <circle cx="300" cy="300" r="238" opacity="0.28" />
        <circle cx="300" cy="300" r="190" opacity="0.16" strokeDasharray="2 7" />
        <circle cx="300" cy="300" r="150" opacity="0.55" strokeWidth="1.25" />
        <circle cx="300" cy="300" r="108" opacity="0.2" />
        <circle cx="300" cy="300" r="66" opacity="0.3" />
        <circle cx="300" cy="300" r="26" opacity="0.5" />
      </g>

      {/* iris spokes */}
      <g stroke="#cbd9d6" opacity="0.14">
        {spokes.map((i) => {
          const angle = (i / spokes.length) * Math.PI * 2 + 0.13
          return (
            <line
              key={i}
              x1={300 + Math.cos(angle) * 26}
              y1={300 + Math.sin(angle) * 26}
              x2={300 + Math.cos(angle) * 150}
              y2={300 + Math.sin(angle) * 150}
            />
          )
        })}
      </g>

      {/* focal arc + crosshair */}
      <path d="M 150 300 A 150 150 0 0 1 300 150" fill="none" stroke="#547c83" strokeWidth="3" />
      <g stroke="#cbd9d6" opacity="0.35">
        <line x1="40" y1="300" x2="132" y2="300" />
        <line x1="468" y1="300" x2="560" y2="300" />
        <line x1="300" y1="40" x2="300" y2="132" />
        <line x1="300" y1="468" x2="300" y2="560" />
      </g>
      <circle cx="300" cy="300" r="3" fill="#c4ab94" />
      <circle cx="195" cy="195" r="4" fill="#c4ab94" />

      {/* scanning line */}
      <g clipPath={`url(#${uid}-clip)`}>
        <g className="scan-anim">
          <rect x="40" y="170" width="520" height="130" fill={`url(#${uid}-trail)`} />
          <rect x="40" y="299" width="520" height="1.5" fill={`url(#${uid}-scan)`} />
        </g>
      </g>
    </svg>
  )
}
