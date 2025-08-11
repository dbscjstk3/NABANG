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

            // 회원가입 완료 시 토큰이 포함되어 있으면 저장
            if (response.data.data.accessToken) {
                localStorage.setItem('accessToken', response.data.data.accessToken)
                localStorage.setItem('refreshToken', response.data.data.refreshToken)
                localStorage.setItem('isLoggedIn', 'true')

                // 회원가입한 사용자 정보 저장 (이메일은 파라미터에서 가져오기)
                localStorage.setItem('userEmail', email)
                localStorage.setItem('isLoggedIn', 'true')
            }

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

            // 토큰 저장 - 서버 응답 구조에 맞게 수정
            if (response.data.access_token) {
                localStorage.setItem('accessToken', response.data.access_token)
                localStorage.setItem('refreshToken', response.data.refresh_token)
                localStorage.setItem('isLoggedIn', 'true')

                // API 기본 헤더에 토큰 설정
                api.defaults.headers.common.Authorization = `Bearer ${response.data.access_token}`
            }

            // 사용자 정보 저장 - 서버 응답 구조에 맞게 수정
            if (response.data.nickname) {
                localStorage.setItem('userNickname', response.data.nickname)
                localStorage.setItem('userId', response.data.user_id) // user_id로 수정
                localStorage.setItem('userEmail', response.data.email)
                localStorage.setItem('userRole', response.data.role)
            }

            return response.data
        } catch (error) {
            throw error
        }
    },

    // 로그아웃
    async logout() {
        try {
            const accessToken = localStorage.getItem('accessToken')
            if (accessToken) {
                // Authorization 헤더 포함하여 요청
                await api.post('/auth/logout', {}, {
                    headers: {
                        'Authorization': `Bearer ${accessToken}`
                    }
                })
            } else {
                // 토큰이 없어도 로그아웃 요청 (SecurityContext 기반)
                await api.post('/auth/logout')
            }
        } catch (error) {
            console.error('로그아웃 에러:', error)
        } finally {
            localStorage.removeItem('accessToken')
            localStorage.removeItem('refreshToken')
            localStorage.removeItem('isLoggedIn')
            localStorage.removeItem('user')
            localStorage.removeItem('userNickname')
            localStorage.removeItem('userId')
            localStorage.removeItem('userEmail')
            localStorage.removeItem('userRole')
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