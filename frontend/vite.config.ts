import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Backend runs on 127.0.0.1:8000; proxy /api so the browser never needs
// to know about a second origin.
//
// Host binding:
//  * On the user's own Windows PC the app is local-only (127.0.0.1).
//  * Inside the Arena sandbox preview, requests arrive through the
//    *.e2b.app preview host, so we bind 0.0.0.0 and allow that host.
const isSandboxPreview = process.env.ARENA_PREVIEW === '1' || process.env.E2B_SANDBOX === '1'

export default defineConfig({
  plugins: [react()],
  server: {
    host: isSandboxPreview ? '0.0.0.0' : '127.0.0.1',
    port: 5173,
    strictPort: true,
    allowedHosts: isSandboxPreview ? true : undefined,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
