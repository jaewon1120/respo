import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    // 브라우저는 Nginx(8080)만 거치므로, HMR 웹소켓도 Nginx가 노출하는 포트를 기준으로 연결한다.
    hmr: {
      clientPort: 8080,
    },
  },
})
