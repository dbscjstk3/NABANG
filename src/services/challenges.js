// src/services/challenge.js
import api from './api.js'

// 항상 배열로 반환
export const fetchProgress = async () => {
  const r = await api.get('/challenges/progress')
  const data = Array.isArray(r.data) ? r.data : (Array.isArray(r.data?.data) ? r.data.data : [])
  return data
}

export const fetchCompletedChallenges = async () => {
  const r = await api.get('/user-challenges/list')
  return Array.isArray(r.data) ? r.data : (Array.isArray(r.data?.data) ? r.data.data : [])
}
