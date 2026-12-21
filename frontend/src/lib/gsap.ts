import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'

// Single registration point so plugins are never registered twice.
gsap.registerPlugin(ScrollTrigger, useGSAP)

export { gsap, ScrollTrigger, useGSAP }

export const NO_PREFERENCE_MOTION = '(prefers-reduced-motion: no-preference)'
