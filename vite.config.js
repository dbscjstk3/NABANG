import { defineConfig } from "vite"
import vue from "@vitejs/plugin-vue"

export default defineConfig({
  plugins: [vue()],
  root: ".",
  build: {
    outDir: "dist",
  },
  resolve: {
    alias: {
      "@": "/src",
    },
  },
  server: {
    port: 5173
  },
  // sockjs-client 오류 해결을 위한 설정 추가
  define: {
    global: "globalThis",
  },
  optimizeDeps: {
    include: ["sockjs-client", "@stomp/stompjs"],
  },
  // 개발 서버 프록시 설정 추가
  server: {
    proxy: {
      "/ws-chat": {
        target: "http://localhost:8080",
        changeOrigin: true,
        ws: true, // WebSocket 프록시 활성화
      },
      "/api": {
        target: "http://localhost:8080",
        changeOrigin: true,
      },
    },
  },
})

