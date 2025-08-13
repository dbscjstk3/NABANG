// services/api_fastapi.js
console.log('[api_fastapi] loaded v1 - unified service');

const API_BASE = '/api/fastapi';

// WS 경로: 우선순위 1) /api/fastapi/ws  2) /ws-chat
function makeWsUrl(path) {
  const proto = location.protocol === 'https:' ? 'wss://' : 'ws://';
  return proto + location.host + path;
}
const WS_PRIMARY = '/api/fastapi/ws';
const WS_FALLBACK = '/ws-chat';

class RealtimeService {
  constructor() {
    this.ws = null;
    this.reconnectTimer = null;
    this.heartbeat = null;
    this._onMessage = null;
    this._onStatus = null;
    this._usingPath = null;
  }

  // == 호출부가 기대하는 REST 메서드들 ==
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

  // username 또는 deviceId 중 무엇을 쓰든 문자열 하나를 받도록 통일
  async getSessionsWindow(idOrUsername, hours = 12) {
    if (!idOrUsername) throw new Error('getSessionsWindow: idOrUsername is required');
    const url =
      `${API_BASE}/realtime/sessions/${encodeURIComponent(idOrUsername)}` +
      `/window?hours=${encodeURIComponent(hours)}`;

    const res = await fetch(url);
    if (!res.ok) {
      const t = await res.text().catch(() => '');
      throw new Error(`getSessionsWindow failed: ${res.status} ${t}`);
    }
    return res.json();
  }

  async getLatest(deviceId) {
    if (!deviceId) throw new Error('getLatest: deviceId is required');
    const res = await fetch(`${API_BASE}/realtime/latest/${encodeURIComponent(deviceId)}`);
    if (!res.ok) {
      const t = await res.text().catch(() => '');
      throw new Error(`getLatest failed: ${res.status} ${t}`);
    }
    return res.json();
  }

  // == WebSocket ==
  connect(onMessage, onStatus) {
    this._onMessage = onMessage;
    this._onStatus = onStatus;
    // 컨트롤러를 반환해 컴포넌트가 .close() 호출할 수 있게 맞춘다
    this._openWs(WS_PRIMARY, /*isFallback*/ false);

    return {
      close: () => this.disconnect(),
      get path() { return this._usingPath; },
    };
  }

  _openWs(path, isFallback) {
    if (this.ws) return;

    const url = makeWsUrl(path);
    this._usingPath = path;

    try {
      this.ws = new WebSocket(url);
    } catch (e) {
      // 즉시 생성 실패면 바로 fallback 시도
      if (!isFallback) return this._openWs(WS_FALLBACK, true);
      this._notifyStatus('error');
      return;
    }

    this.ws.onopen = () => {
      this._notifyStatus('connected');
      this.heartbeat = setInterval(() => {
        try { this.ws.send('ping'); } catch {}
      }, 25000);
    };

    this.ws.onmessage = (evt) => {
      const raw = evt.data;
      try {
        const msg = typeof raw === 'string' ? JSON.parse(raw) : raw;
        this._onMessage && this._onMessage(msg);
      } catch {
        // ping/pong 같은 문자열은 무시
      }
    };

    this.ws.onerror = () => {
      this._notifyStatus('error');
    };

    this.ws.onclose = () => {
      this._notifyStatus('disconnected');
      if (this.heartbeat) clearInterval(this.heartbeat);
      this.ws = null;

      // 1) 주 경로에서 실패했다면 fallback 시도
      if (!isFallback && this._usingPath === WS_PRIMARY) {
        this._openWs(WS_FALLBACK, true);
        return;
      }
      // 2) 재연결 루프
      this.reconnectTimer = setTimeout(() => this._openWs(this._usingPath, isFallback), 1500);
    };
  }

  _notifyStatus(s) {
    try { this._onStatus && this._onStatus(s); } catch {}
  }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    if (this.heartbeat) clearInterval(this.heartbeat);
    try { this.ws && this.ws.close(); } catch {}
    this.ws = null;
  }
}

// ✅ default 인스턴스 + named 함수 모두 제공 (호환 보장)
const instance = new RealtimeService();
export default instance;
export const connectSensor = (...a) => instance.connectSensor(...a);
export const getSessionsWindow = (...a) => instance.getSessionsWindow(...a);
export const getLatest = (...a) => instance.getLatest(...a);
export const connect = (...a) => instance.connect(...a);
export const disconnect = (...a) => instance.disconnect(...a);
