// src/services/api_fastapi.js
import axios from 'axios'

// 필요한 경우 토큰 꺼내기 (없으면 제거해도 됨)
function getToken() {
  try { return localStorage.getItem('accessToken') || '' } catch { return '' }
}

const app = axios.create({
  baseURL: '/api/fastapi',      // Nginx 프록시 기준
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' }
})

app.interceptors.request.use((config) => {
  const token = getToken()
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export default app