import axios from 'axios'

// API 기본 설정
const api = axios.create({
  baseURL: 'http://localhost:8080/api/spring', // Spring Boot 기본 포트
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'X-Requested-With': "XMLHttpRequest"
  },
  withCredentials: true // CORS credentials 설정
})

// 요청 인터셉터 - 토큰 추가
api.interceptors.request.use((config) => {
  const token =
    localStorage.getItem('accessToken') ||
    localStorage.getItem('authToken') ||
    localStorage.getItem('token') ||
    localStorage.getItem('jwt');

  if (token && token !== 'null' && token !== 'undefined') {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// 응답 인터셉터 - 에러 처리
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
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