//services/sessionService.js
import app from './api_fastapi'

export default {
  async fetchSessions(deviceId, dateStr = null) {
    const params = {}
    if (dateStr) params.date = dateStr
    const { data } = await app.get(`/studytime/sessions/${encodeURIComponent(deviceId)}`, { params })
    return data
  }
}
