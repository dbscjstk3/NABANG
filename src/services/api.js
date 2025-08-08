import axios from 'axios'

// API 기본 설정
const api = axios.create({
  baseURL: 'http://i13a101.p.ssafy.io/api/spring', // Spring Boot 기본 포트
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true // CORS credentials 설정
})

// 요청 인터셉터 - 토큰 추가
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('accessToken')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 응답 인터셉터 - 에러 처리
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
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