// src/services/realtimeService.js
const ORIGIN = (location.protocol === 'https:' ? 'https://' : 'http://') + location.host
const API_BASE = ORIGIN + '/api/fastapi'
const WS_URL = (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/api/fastapi/ws'

class RealtimeService {
  constructor() {
    this.ws = null
    this.reconnectTimer = null
    this.heartbeat = null
  }

  async fetchLatest(deviceId) {
    const res = await fetch(`${API_BASE}/realtime/latest/${encodeURIComponent(deviceId)}`)
    if (!res.ok) throw new Error('latest fetch failed')
    return await res.json()
  }

  async sendDecision(deviceId, decision) {
    const token = localStorage.getItem('accessToken') || ''  // 스프링에서 저장한 JWT
    const res = await fetch(`${API_BASE}/control/decision`, {
        method: 'POST',
        headers: {
        'Content-Type': 'application/json',
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
        },
        body: JSON.stringify({ device_id: deviceId, decision })
    })
    if (!res.ok) {
        const t = await res.text().catch(()=>'')
        throw new Error(`decision post failed: ${res.status} ${t}`)
    }
    return await res.json()
  }


  connect(onMessage, onStatus) {
    if (this.ws) return

    const open = () => {
      this.ws = new WebSocket(WS_URL)

      this.ws.onopen = () => {
        onStatus && onStatus('connected')
        this.heartbeat = setInterval(() => {
          try { this.ws && this.ws.send('ping') } catch {}
        }, 25000)
      }

      this.ws.onmessage = (evt) => {
        try {
          const data = JSON.parse(evt.data)
          onMessage && onMessage(data)
        } catch {}
      }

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
