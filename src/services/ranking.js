import api from './api.js'

export function fetchStudyTimeRanking(topN = 100) {
    return api.get('/ranking/study-time', {params: {top_n: topN}})
}