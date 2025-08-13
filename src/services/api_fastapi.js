// services/api_fastapi.js
import app from './api' // 기존 공용 axios 인스턴스
const API_BASE = '/api/fastapi'
const WS_URL = (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/api/fastapi/ws'

const RealtimeService = {
  async fetchLatest(deviceId) {
    const { data } = await app.get(`${API_BASE}/realtime/latest/${encodeURIComponent(deviceId)}`)
    return data
  },

  async sendDecision(deviceId, decision, targetMinutes) {
    const payload = { device_id: deviceId, decision }
    if (String(decision).toLowerCase() === 'on') {
      payload.target_time = parseInt(targetMinutes ?? 0, 10)
    }
    const { data } = await app.post(`${API_BASE}/control/decision`, payload)
    return data
  },

  connect(onMessage, onStatus) {
    let ws = null, reconnectTimer = null, heartbeat = null
    const open = () => {
      ws = new WebSocket(WS_URL)
      ws.onopen = () => {
        onStatus && onStatus('connected')
        heartbeat = setInterval(() => { try { ws && ws.send('ping') } catch(e){} }, 25000)
      }
      ws.onmessage = (evt) => {
        try { onMessage && onMessage(JSON.parse(evt.data)) } catch(e){}
      }
      ws.onerror = () => onStatus && onStatus('error')
      ws.onclose = () => {
        onStatus && onStatus('disconnected')
        if (heartbeat) clearInterval(heartbeat)
        reconnectTimer = setTimeout(open, 1500)
      }
    }
    open()
    return {
      close() {
        if (reconnectTimer) clearTimeout(reconnectTimer)
        if (heartbeat) clearInterval(heartbeat)
        try { ws && ws.close() } catch(e){}
      }
    }
  }
}

export default RealtimeService
