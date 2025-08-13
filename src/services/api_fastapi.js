// src/services/api_fastapi.js
// 공용 axios 인스턴스
import app from './api'

// ✅ FastAPI의 프리픽스가 /api/fastapi 라는 전제
const API_BASE = '/api/fastapi'

// ✅ 웹소켓 엔드포인트
const WS_URL =
  (location.protocol === 'https:' ? 'wss://' : 'ws://') +
  location.host +
  '/api/fastapi/ws'

// JSON GET 헬퍼
async function getJSON(url) {
  const r = await fetch(url, { headers: { Accept: 'application/json' } })
  if (!r.ok) throw new Error(`HTTP ${r.status} ${r.statusText}`)
  return r.json()
}

const RealtimeService = {
  // 최신 1건
  async fetchLatest(deviceId) {
    const { data } = await app.get(
      `${API_BASE}/realtime/latest/${encodeURIComponent(deviceId)}`
    )
    return data
  },

  // 🔥 최근 N시간 세션(백엔드 /realtime/sessions/{device_id}/window)
  async getSessionsWindow(deviceId, hours = 12) {
    const url = `${API_BASE}/realtime/sessions/${encodeURIComponent(
      deviceId
    )}/window?hours=${hours}`
    return await getJSON(url)
  },

  // 제어(공부 on/off 등) – 필요 시 사용
  async sendDecision(deviceId, decision, targetMinutes) {
    const payload = { device_id: deviceId, decision }
    if (String(decision).toLowerCase() === 'on') {
      payload.target_time = parseInt(targetMinutes ?? 0, 10)
    }
    const { data } = await app.post(`${API_BASE}/control/decision`, payload)
    return data
  },

  // 웹소켓 연결 (자동 재연결 + ping)
  connect(onMessage, onStatus) {
    let ws = null
    let reconnectTimer = null
    let heartbeat = null

    const open = () => {
      ws = new WebSocket(WS_URL)

      ws.onopen = () => {
        onStatus && onStatus('connected')
        heartbeat = setInterval(() => {
          try {
            ws && ws.send('ping')
          } catch (e) {}
        }, 25000)
      }

      ws.onmessage = (evt) => {
        try {
          // 서버는 ensure_ascii=False로 브로드캐스트하므로 문자열 → JSON
          const parsed = JSON.parse(evt.data)
          onMessage && onMessage(parsed)
        } catch (e) {
          // 혹시 JSON이 아니면 원문 넘김
          onMessage && onMessage(evt.data)
        }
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
        try {
          ws && ws.close()
        } catch (e) {}
      },
    }
  },
}

export default RealtimeService
