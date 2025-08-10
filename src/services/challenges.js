import api from './api.js'

export const fetchProgress = () =>
    api.get('/challenges/progress').then(r => r.data)
  
  export const fetchCompletedChallenges = () =>
    api.get('/user-challenges/list').then(r => r.data)