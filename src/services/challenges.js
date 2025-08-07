import api from './api.js'

export default {
    fetchProgress() {
        return api.get('/challenges/progress')
    },
    fetchCompletedChallenges() {
        return api.get('/user-challenges/list')
    }
}