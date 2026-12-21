import { createContext, useContext } from 'react'

export interface IntroContextValue {
  /** True once the opening reveal has finished (or was skipped). */
  introDone: boolean
  /** Whether the opening reveal should be shown at all. */
  shouldPlay: boolean
  finish: () => void
}

export const IntroContext = createContext<IntroContextValue>({
  introDone: true,
  shouldPlay: false,
  finish: () => {},
})

export function useIntro() {
  return useContext(IntroContext)
}
