import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("/node_modules/")) {
            if (/\/(gsap|@gsap)\//.test(id)) return "scroll-motion"
            if (/\/(motion|framer-motion|motion-dom|motion-utils)\//.test(id)) return "interface-motion"
            if (/\/(react|react-dom|react-router|react-router-dom|scheduler)\//.test(id)) return "react-core"
          }
        },
      },
    },
  },
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
})
