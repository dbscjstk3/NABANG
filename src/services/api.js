import axios from 'axios'

// API 기본 설정
const api = axios.create({
  baseURL: '/api/spring', // Spring Boot 기본 포트
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    'X-Requested-With': 'XMLHttpRequest'
  },
  withCredentials: true // CORS credentials 설정
})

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

// 401 처리: 리프레시 토큰으로 재발급 후 원요청 재시도
let isRefreshing = false
let queue = []

function onRefreshed(newToken) {
  queue.forEach((p) => p.resolve(newToken))
  queue = []
}
function addToQueue() {
  return new Promise((resolve, reject) => {
    queue.push({ resolve, reject })
  })
}

// 응답 인터셉터 - 에러 처리
api.interceptors.response.use(
  (response) =>  response,
  async (error) => {
    const { response, config } = error
    if (!response) return Promise.reject(error)
    const status = response.status
    const url = config?.url || ''  

   // 로그인/재발급 자체는 제외하고, 첫 401에만 시도
    if (status === 401 && !config.__isRetry && !url.endsWith('/auth/login') && !url.endsWith('/auth/reissue')) {
      const refreshToken = localStorage.getItem('refreshToken')
      if (!refreshToken) {
        cleanupAndRedirect()
        return Promise.reject(error)
      }

      try {
        if (isRefreshing) {
          const newToken = await addToQueue()
          config.__isRetry = true
          config.headers.Authorization = `Bearer ${newToken}`
          return api(config)
        }

        isRefreshing = true

        // 재발급 요청은 axios 원본으로 (순환 방지)
        const res = await axios.post('/api/spring/auth/reissue', { refreshToken })
        const d = res?.data?.data ?? res?.data ?? {}
        const newAccess = d.access_token ?? d.accessToken ?? d.token
        const newRefresh = d.refresh_token ?? d.refreshToken

        if (!newAccess) throw new Error('No access token in reissue response')

        localStorage.setItem('accessToken', newAccess)
        if (newRefresh) localStorage.setItem('refreshToken', newRefresh)

        isRefreshing = false
        onRefreshed(newAccess)

        config.__isRetry = true
        config.headers.Authorization = `Bearer ${newAccess}`
        return api(config)
      } catch (e) {
        isRefreshing = false
        queue = []
        cleanupAndRedirect()
        return Promise.reject(e)
      }
    }

    return Promise.reject(error)
  }
)

function cleanupAndRedirect() {
  localStorage.removeItem('accessToken')
  localStorage.removeItem('refreshToken')
  localStorage.removeItem('isLoggedIn')
  localStorage.removeItem('user')
  localStorage.removeItem('userNickname')
  localStorage.removeItem('userId')
  localStorage.removeItem('userEmail')
  localStorage.removeItem('userRole')
  if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
    window.location.href = '/login'
  }
}

export default api 

export function fetchProgress() {
  return api.get('/challenges/progress')
}