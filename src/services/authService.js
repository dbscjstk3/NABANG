import api from './api.js'

export const authService = {
  // 회원가입 1단계: 정보 제출 및 인증코드 발송
  async signup(signupData) {
    try {
      const response = await api.post('/auth/signup', {
        email: signupData.email,
        password: signupData.password,
        nickname: signupData.nickname,
        deviceId: signupData.deviceId
      })
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 회원가입 2단계: 인증 코드 확인 및 회원가입 완료
  async verifySignup(email, code) {
    try {
      const response = await api.post('/auth/verify-signup', {
        email: email,
        code: code
      })
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 인증 코드 재발송
  async resendCode(email) {
    try {
      const response = await api.post('/auth/resend-code', {
        email: email
      })
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 로그인
  async login(credentials) {
    try {
      const response = await api.post('/auth/login', {
        email: credentials.email,
        password: credentials.password
      })
      
      // 토큰 저장
      if (response.data.data.accessToken) {
        localStorage.setItem('accessToken', response.data.data.accessToken)
        localStorage.setItem('refreshToken', response.data.data.refreshToken)
        localStorage.setItem('isLoggedIn', 'true')
        
        // 사용자 정보 저장
        if (response.data.data.nickname) {
          localStorage.setItem('userNickname', response.data.data.nickname)
          localStorage.setItem('userId', response.data.data.userId)
          localStorage.setItem('userEmail', response.data.data.email)
          localStorage.setItem('userRole', response.data.data.role)
        }
      }
      
      return response.data
    } catch (error) {
      throw error
    }
  },

  // 로그아웃
  async logout() {
    try {
      await api.post('/auth/logout')
    } catch (error) {
      console.error('로그아웃 에러:', error)
    } finally {
      localStorage.removeItem('accessToken')
      localStorage.removeItem('refreshToken')
      localStorage.removeItem('isLoggedIn')
      localStorage.removeItem('user')
    }
  },

  // 토큰 재발급
  async reissueToken() {
    try {
      const refreshToken = localStorage.getItem('refreshToken')
      if (!refreshToken) {
        throw new Error('리프레시 토큰이 없습니다.')
      }

      const response = await api.post('/auth/reissue', {
        refreshToken: refreshToken
      })
      
      if (response.data.data.accessToken) {
        localStorage.setItem('accessToken', response.data.data.accessToken)
        localStorage.setItem('refreshToken', response.data.data.refreshToken)
      }
      
      return response.data
    } catch (error) {
      throw error
    }
  }
} 