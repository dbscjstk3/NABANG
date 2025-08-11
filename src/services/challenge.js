// src/services/challenge.js
import api from './api.js'

// 항상 배열로 반환
export const fetchProgress = async () => {
  try {
    console.log('🔍 챌린지 진행률 로드 시작')
    const r = await api.get('/challenges/progress')
    console.log('🔍 챌린지 진행률 API 응답:', r.data)

    const data = Array.isArray(r.data) ? r.data : (Array.isArray(r.data?.data) ? r.data.data : [])
    console.log('🔍 추출된 챌린지 진행률:', data)
    return data
  } catch (error) {
    console.warn('🔍 챌린지 진행률 로드 실패:', error.message)
    // 에러 발생 시 빈 배열 반환
    return []
  }
}

export const fetchCompletedChallenges = async () => {
  try {
    console.log('🔍 완료된 챌린지 로드 시작')
    const r = await api.get('/user-challenges/list')
    console.log('🔍 완료된 챌린지 API 응답:', r.data)

    const data = Array.isArray(r.data) ? r.data : (Array.isArray(r.data?.data) ? r.data.data : [])
    console.log('🔍 추출된 완료된 챌린지:', data)
    return data
  } catch (error) {
    console.warn('🔍 완료된 챌린지 로드 실패:', error.message)
    // 에러 발생 시 빈 배열 반환
    return []
  }
}
