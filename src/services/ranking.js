import api from './api'

export function fetchStudyTimeRanking(topN = 100) {
    return api.get('/ranking/study-time', {params: {top_n: topN}})
}