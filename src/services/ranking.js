import api from './api.js'

export async function fetchStudyTimeRanking(topN = 100) {
  try {
    const r = await api.get('/ranking/study-time', { params: { top_n: topN } })
    const data = Array.isArray(r.data) ? r.data : (r.data?.data ?? r.data?.result ?? [])
    if (Array.isArray(data) && data.length) return { data }

  } catch (e) {
    console.warn('[ranking] Spring 호출 실패', e?.response?.status, e?.message)
  }
}