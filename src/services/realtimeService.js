// services/realtimeService.js
const WS_URL = (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/api/fastapi/ws';
const API_BASE = (location.protocol === 'https:' ? 'https://' : 'http://') + location.host + '/api/fastapi';

class RealtimeService {
  constructor() {
    this.ws = null;
    this.handlers = [];
    this.reconnectTimer = null;
    this.heartbeat = null;
  }

  async fetchLatest(deviceId) {
    const res = await fetch(`${API_BASE}/realtime/latest/${encodeURIComponent(deviceId)}`);
    if (!res.ok) throw new Error('latest fetch failed');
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
          const msg = JSON.parse(evt.data); // redis_stream_consumer.broadcast_json 포맷
          onMessage?.(msg);
        } catch {
          // 무시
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
