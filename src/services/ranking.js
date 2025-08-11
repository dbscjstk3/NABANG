import api from './api.js'

export async function fetchStudyTimeRanking(topN = 100) {
  try {
    const r = await api.get('/ranking/study-time', { params: { top_n: topN } })
    console.log('🔍 랭킹 API 원본 응답:', r.data) // 디버깅 로그 추가

    const data = Array.isArray(r.data) ? r.data : (r.data?.data ?? r.data?.result ?? [])
    console.log('🔍 추출된 랭킹 데이터:', data) // 디버깅 로그 추가

    return { data } // 항상 객체를 반환

  } catch (e) {
    console.warn('[ranking] Spring 호출 실패', e?.response?.status, e?.message)
    // 실패 시에도 빈 배열을 가진 객체 반환
    return { data: [] }
  }
}