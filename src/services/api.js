import axios from 'axios'

// API 기본 설정
const api = axios.create({
  baseURL: '/api/spring', // Spring Boot 기본 포트
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'X-Requested-With': "XMLHttpRequest"
  },
  withCredentials: true // CORS credentials 설정
})

// ✅ 새로고침 후 첫 요청에도 토큰 붙게: 인스턴스 생성 직후 한 번 세팅
const saved = localStorage.getItem('accessToken')
if (saved && saved !== 'null' && saved !== 'undefined') {
  api.defaults.headers.common.Authorization = `Bearer ${saved}`
}

// 요청 인터셉터: 항상 최신 토큰을 붙임
api.interceptors.request.use((config) => {
  const token =
    localStorage.getItem('accessToken') ||
    localStorage.getItem('authToken') ||
    localStorage.getItem('token') ||
    localStorage.getItem('jwt')

  if (token && token !== 'null' && token !== 'undefined') {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 응답 인터셉터 - 에러 처리
api.interceptors.response.use(
  (response) =>  response,
  async (error) => {
    if (error.code === 'ERR_NETWORK') {
      console.error('네트워크 에러 또는 CORS 문제:', error.message)
      // 사용자에게 네트워크 문제 알림
    }

    if (error.response?.status === 401) {
      // 토큰 만료 시 로그아웃 처리
      localStorage.removeItem('accessToken')
      localStorage.removeItem('refreshToken')
      localStorage.removeItem('isLoggedIn')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api 

export function fetchProgress() {
  return api.get('/challenges/progress')
}