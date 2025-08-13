// services/realtimeService.js
const WS_URL =
  (location.protocol === 'https:' ? 'wss://' : 'ws://') +
  location.host +
  '/ws-chat';

const API_BASE = '/api/fastapi';

class RealtimeService {
  constructor() {
    this.ws = null;
    this.handlers = [];
    this.reconnectTimer = null;
    this.heartbeat = null;
  }

  // === 여기가 호출부에서 쓰던 이름들 ===
  async connectSensor(deviceId) {
    if (!deviceId) throw new Error('connectSensor: deviceId is required');
    const res = await fetch(`${API_BASE}/realtime/connect/${encodeURIComponent(deviceId)}`, {
      method: 'POST',
    });
    if (!res.ok) {
      const t = await res.text().catch(() => '');
      throw new Error(`connectSensor failed: ${res.status} ${t}`);
    }
    return res.json();
  }

  async getSessionsWindow(username, hours = 12) {
    if (!username) throw new Error('getSessionsWindow: username is required');
    const url =
      `${API_BASE}/realtime/sessions/${encodeURIComponent(username)}` +
      `/window?hours=${encodeURIComponent(hours)}`;

    const res = await fetch(url);
    if (!res.ok) {
      const t = await res.text().catch(() => '');
      throw new Error(`getSessionsWindow failed: ${res.status} ${t}`);
    }
    return res.json();
  }
  // === 여기까지 추가 ===

  async fetchLatest(deviceId) {
    if (!deviceId) throw new Error('fetchLatest: deviceId is required');
    const res = await fetch(`${API_BASE}/realtime/latest/${encodeURIComponent(deviceId)}`);
    if (!res.ok) throw new Error(`latest fetch failed: ${res.status}`);
    return await res.json();
  }

  connect(onMessage, onStatus) {
    if (this.ws) return;

    const open = () => {
      this.ws = new WebSocket(WS_URL);

      this.ws.onopen = () => {
        onStatus?.('connected');
        this.heartbeat = setInterval(() => {
          try { this.ws.send('ping'); } catch {}
        }, 25000);
      };

      this.ws.onmessage = (evt) => {
        try {
          // 서버에서 주는 JSON 메시지만 처리
          const msg = JSON.parse(evt.data);
          onMessage?.(msg);
        } catch {
          // ping/pong 등 텍스트는 무시
        }
      };

      this.ws.onerror = () => {
        onStatus?.('error');
      };

      this.ws.onclose = () => {
        onStatus?.('disconnected');
        if (this.heartbeat) clearInterval(this.heartbeat);
        this.ws = null;
        this.reconnectTimer = setTimeout(open, 1500);
      };
    };

    open();
  }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    if (this.heartbeat) clearInterval(this.heartbeat);
    try { this.ws?.close(); } catch {}
    this.ws = null;
  }
}

export default new RealtimeService();
