// src/services/challenge.js
import api from './api.js'

// 항상 배열로 반환
export const fetchProgress = async () => {
  try {
    console.log('🔍 챌린지 진행률 로드 시작')
    console.log('🔍 API 요청 URL:', '/challenges/progress')

    const r = await api.get('/challenges/progress')
    console.log('🔍 챌린지 진행률 API 응답 전체:', r)
    console.log('🔍 챌린지 진행률 API 응답 데이터:', r.data)
    console.log('🔍 응답 상태:', r.status)

    const data = Array.isArray(r.data) ? r.data : (Array.isArray(r.data?.data) ? r.data.data : [])
    console.log('🔍 추출된 챌린지 진행률:', data)
    console.log('🔍 데이터 타입:', typeof data, '길이:', data.length)
    return data
  } catch (error) {
    console.error('❌ 챌린지 진행률 로드 실패')
    console.error('❌ 에러 메시지:', error.message)
    console.error('❌ 에러 상태:', error.response?.status)
    console.error('❌ 에러 응답:', error.response?.data)
    console.error('❌ 전체 에러 객체:', error)

    // 네트워크 오류인지 서버 오류인지 구분
    if (!error.response) {
      console.error('❌ 네트워크 연결 오류 - 서버에 연결할 수 없습니다')
    } else if (error.response.status === 404) {
      console.error('❌ API 엔드포인트를 찾을 수 없습니다: /challenges/progress')
    } else if (error.response.status === 401) {
      console.error('❌ 인증 오류 - 로그인이 필요합니다')
    } else if (error.response.status >= 500) {
      console.error('❌ 서버 내부 오류')
    }

    // 에러 발생 시 빈 배열 반환
    return []
  }
}

export const fetchCompletedChallenges = async () => {
  try {
    console.log('🔍 완료된 챌린지 로드 시작')
    console.log('🔍 API 요청 URL:', '/user-challenges/list')

    const r = await api.get('/user-challenges/list')
    console.log('🔍 완료된 챌린지 API 응답 전체:', r)
    console.log('🔍 완료된 챌린지 API 응답 데이터:', r.data)
    console.log('🔍 응답 상태:', r.status)

    const data = Array.isArray(r.data) ? r.data : (Array.isArray(r.data?.data) ? r.data.data : [])
    console.log('🔍 추출된 완료된 챌린지:', data)
    console.log('🔍 데이터 타입:', typeof data, '길이:', data.length)
    return data
  } catch (error) {
    console.error('❌ 완료된 챌린지 로드 실패')
    console.error('❌ 에러 메시지:', error.message)
    console.error('❌ 에러 상태:', error.response?.status)
    console.error('❌ 에러 응답:', error.response?.data)
    console.error('❌ 전체 에러 객체:', error)

    // 네트워크 오류인지 서버 오류인지 구분
    if (!error.response) {
      console.error('❌ 네트워크 연결 오류 - 서버에 연결할 수 없습니다')
    } else if (error.response.status === 404) {
      console.error('❌ API 엔드포인트를 찾을 수 없습니다: /user-challenges/list')
    } else if (error.response.status === 401) {
      console.error('❌ 인증 오류 - 로그인이 필요합니다')
    } else if (error.response.status >= 500) {
      console.error('❌ 서버 내부 오류')
    }

    // 에러 발생 시 빈 배열 반환
    return []
  }
}
