// src/services/ranking.js
import api from './api.js'

export const fetchStudyTimeRanking = async (topN = 1000) => {
  const r = await api.get('/ranking/study-time', { params: { top_n: topN } })
  // 백엔드가 [] 또는 { data: [] } 둘 다 올 수 있으니 정규화
  return Array.isArray(r.data) ? r.data
       : Array.isArray(r.data?.data) ? r.data.data
       : []
}