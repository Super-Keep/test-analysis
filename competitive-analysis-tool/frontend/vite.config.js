import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  optimizeDeps: {
    include: [
      'react',
      'react-dom',
      'react-dom/client',
      'react-router-dom',
      'marked',
    ],
  },
  server: {
    proxy: {
      '/api': 'http://localhost:8000'
    }
  }
})
