import api from './api.js'

export const authService = {
    // 회원가입 1단계: 정보 제출 및 인증코드 발송
    async signup(signupData) {
        try {
            console.log('🔍 회원가입 요청 데이터:', signupData)

            const deviceId = String(signupData.deviceId ?? '').trim()
            if (!deviceId) throw new Error('디바이스 ID를 입력해주세요.')

            const requestData = {
                email: (signupData.email ?? '').trim(),
                password: signupData.password,
                nickname: (signupData.nickname ?? '').trim(),
                // 백엔드가 어느 케이스를 쓰든 맞추도록 둘 다 보냄
                device_id: deviceId
            }
            console.log('🔍 서버로 전송할 데이터:', requestData)

            const response = await api.post('/auth/signup', requestData)
            console.log('🔍 회원가입 응답:', response.data)
            return response.data
            
        } catch (error) {
            console.error('🔍 회원가입 에러 상세:', error.response?.data || error.message)
            throw error
        }
    },

    // 회원가입 2단계: 인증 코드 확인 및 회원가입 완료
    async verifySignup(email, code) {
        try {
            const res = await api.post('/auth/verify-signup', {email, code})
            
            console.log('🔍 회원가입 인증 완료 응답 전체:', JSON.stringify(res.data, null, 2))

            const d = res?.data?.data ?? res?.data ?? {}
            console.log('🔍 파싱된 사용자 데이터:', JSON.stringify(d, null, 2))

            const accessToken  = d.access_token  ?? d.accessToken  ?? d.token ?? ''
            const refreshToken = d.refresh_token ?? d.refreshToken ?? ''

            if (accessToken) {
                localStorage.setItem('accessToken', accessToken)
                if (refreshToken) localStorage.setItem('refreshToken', refreshToken)
                localStorage.setItem('isLoggedIn', 'true')

                // 데이터 저장 전 각각 로깅
                console.log('🔍 저장할 닉네임:', d.nickname)
                console.log('🔍 저장할 티어:', d.tier)
                console.log('🔍 저장할 사용자ID:', d.user_id ?? d.userId)
                console.log('🔍 저장할 경험치:', d.ex_point ?? d.exp_point ?? d.exPoint ?? d.exp)

                // 사용자 정보가 있으면 저장
                if (d.nickname)  localStorage.setItem('userNickname', d.nickname)
                if (d.user_id ?? d.userId) localStorage.setItem('userId', String(d.user_id ?? d.userId)) // Long 타입을 String으로 저장
                if (d.email)     localStorage.setItem('userEmail', d.email)
                if (d.role)      localStorage.setItem('userRole', d.role)
                if (d.tier)      localStorage.setItem('userTier', d.tier)
                if (d.ex_point ?? d.exp_point ?? d.exPoint ?? d.exp)  localStorage.setItem('userExp', String(d.ex_point ?? d.exp_point ?? d.exPoint ?? d.exp))

                // 사용자 정보가 응답에 없는 경우, 별도로 사용자 정보를 조회
                if (!d.nickname || !d.tier) {
                    console.log('🔍 사용자 정보가 응답에 없어서 별도 조회를 시도합니다.')
                    try {
                        const userInfoResponse = await api.get('/auth/me', {
                            headers: {
                                'Authorization': `Bearer ${accessToken}`
                            }
                        })

                        console.log('🔍 사용자 정보 조회 응답:', JSON.stringify(userInfoResponse.data, null, 2))

                        const userInfo = userInfoResponse?.data?.data ?? userInfoResponse?.data ?? {}

                        if (userInfo.nickname)  localStorage.setItem('userNickname', userInfo.nickname)
                        if (userInfo.user_id ?? userInfo.userId) localStorage.setItem('userId', String(userInfo.user_id ?? userInfo.userId)) // Long 타입을 String으로 저장
                        if (userInfo.email)     localStorage.setItem('userEmail', userInfo.email)
                        if (userInfo.role)      localStorage.setItem('userRole', userInfo.role)
                        if (userInfo.tier)      localStorage.setItem('userTier', userInfo.tier)
                        if (userInfo.ex_point ?? userInfo.exp_point ?? userInfo.exPoint ?? userInfo.exp)  localStorage.setItem('userExp', String(userInfo.ex_point ?? userInfo.exp_point ?? userInfo.exPoint ?? userInfo.exp))

                        console.log('🔍 조회한 사용자 정보로 localStorage 업데이트 완료')
                    } catch (userInfoError) {
                        console.error('🔍 사용자 정보 조회 실패:', userInfoError.response?.data || userInfoError.message)
                        // 사용자 정보 조회에 실패해도 회원가입은 성공한 것으로 처리
                    }
                }

                // 저장 후 확인
                console.log('🔍 localStorage에 저장된 닉네임:', localStorage.getItem('userNickname'))
                console.log('🔍 localStorage에 저장된 티어:', localStorage.getItem('userTier'))
            } else {
                console.error('🔍 accessToken이 없습니다. 응답 구조를 확인하세요.')
            }

            return res.data
        } catch (error) {
            console.error('🔍 회원가입 인증 에러:', error.response?.data || error.message)
            throw error
        }
    },

    // 인증 코드 재발송
    async resendCode(email) {
        try {
        const response = await api.post('/auth/resend-code', { email })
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

            const d = response?.data?.data ?? response?.data ?? {}

            const accessToken  = d.access_token  ?? d.accessToken  ?? d.token ?? ''
            const refreshToken = d.refresh_token ?? d.refreshToken ?? ''

            if (!accessToken) throw new Error('서버가 access_token을 반환하지 않았습니다.')

            localStorage.setItem('accessToken', accessToken)
            if (refreshToken) localStorage.setItem('refreshToken', refreshToken)
            localStorage.setItem('isLoggedIn', 'true')

            // 유저 정보도 snake_case 대응
            if (d.nickname)  localStorage.setItem('userNickname', d.nickname)
            if (d.user_id ?? d.userId) localStorage.setItem('userId', String(d.user_id ?? d.userId)) // Long 타입을 String으로 저장
            if (d.email)     localStorage.setItem('userEmail', d.email)
            if (d.role)      localStorage.setItem('userRole', d.role)
            if (d.tier)      localStorage.setItem('userTier', d.tier)
            if (d.ex_point ?? d.exp_point ?? d.exPoint ?? d.exp)   localStorage.setItem('userExp', String(d.ex_point ?? d.exp_point ?? d.exPoint ?? d.exp))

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
            localStorage.removeItem('userTier')
            localStorage.removeItem('userExp')
        }
    },

    // 토큰 재발급
    async reissueToken() {
        try {
            const refreshToken = localStorage.getItem('refreshToken')
            if (!refreshToken) {
                throw new Error('리프레시 토큰이 없습니다.')
            }

            const res = await api.post('/auth/reissue', {refreshToken})

            const d = res?.data?.data ?? res?.data ?? {}
            const newAccess  = d.access_token  ?? d.accessToken  ?? d.token
            const newRefresh = d.refresh_token ?? d.refreshToken

            if (newAccess)  localStorage.setItem('accessToken', newAccess)
            if (newRefresh) localStorage.setItem('refreshToken', newRefresh)

            return res.data
        } catch (error) {
            throw error
        }
    },
}