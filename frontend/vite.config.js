import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Vite пересылает /api и /media в Django, поэтому CORS при разработке не нужен
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:8000',
      '/media': 'http://127.0.0.1:8000',
    },
  },
})
