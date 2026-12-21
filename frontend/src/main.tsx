import { StrictMode, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import './styles/fonts.css'
import '@fontsource/instrument-serif/latin-400.css'
import '@fontsource/instrument-serif/latin-400-italic.css'
import './styles/index.css'
import { App } from './App'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      {/* Auth pages are lazy and sit outside a layout, so they need their own boundary. */}
      <Suspense fallback={<div className="min-h-svh" aria-busy="true" />}>
        <App />
      </Suspense>
    </BrowserRouter>
  </StrictMode>,
)
