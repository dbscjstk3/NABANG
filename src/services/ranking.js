import api from './api'

export function fetchStudyTimeRanking(tonN = 100) {
    return api.get('/ranking/study-time', {params: {top_n: topN}})
}