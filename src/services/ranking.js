import api from './api.js'

export async function fetchStudyTimeRanking(topN = 100) {
  const r = await api.get('/ranking/study-time', { params: { top_n: topN } })
  // 항상 배열로 통일
  return Array.isArray(r.data) ? r.data
       : (Array.isArray(r.data?.data) ? r.data.data : [])
}