// services/realtimeService.js
import app from './api_fastapi'  

const WS_URL =
  (location.protocol === 'https:' ? 'wss://' : 'ws://') +
  location.host +
  '/api/fastapi/ws'

class RealtimeService {
  constructor() {
    this.ws = null
    this.reconnectTimer = null
    this.heartbeat = null
  }

  async fetchLatest(deviceId) {
    const { data } = await app.get(`/realtime/latest/${encodeURIComponent(deviceId)}`)
    return data
  }

  async sendDecision(deviceId, decision) {
    const { data } = await app.post('/control/decision', { device_id: deviceId, decision })
    return data
  }

  connect(onMessage, onStatus) {
    if (this.ws) return
    const open = () => {
      this.ws = new WebSocket(WS_URL)
      this.ws.onopen = () => {
        onStatus && onStatus('connected')
        this.heartbeat = setInterval(() => { try { this.ws && this.ws.send('ping') } catch {} }, 25000)
      }
      this.ws.onmessage = (evt) => { try { onMessage && onMessage(JSON.parse(evt.data)) } catch {} }
      this.ws.onerror = () => onStatus && onStatus('error')
      this.ws.onclose = () => {
        onStatus && onStatus('disconnected')
        if (this.heartbeat) clearInterval(this.heartbeat)
        this.ws = null
        this.reconnectTimer = setTimeout(open, 1500)
      }
    }
    open()
  }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer)
    if (this.heartbeat) clearInterval(this.heartbeat)
    try { this.ws && this.ws.close() } catch {}
    this.ws = null
  }
}

export default new RealtimeService()
