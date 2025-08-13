// services/api_fastapi.js
console.log('[api_fastapi] loaded v2 - unified service');

const API_BASE = '/api/fastapi';
const WS_PRIMARY = '/api/fastapi/ws';
const WS_FALLBACK = '/ws-chat';

function wsURL(path) {
  const proto = location.protocol === 'https:' ? 'wss://' : 'ws://';
  return proto + location.host + path;
}

class RealtimeService {
  constructor() {
    this.ws = null;
    this.reconnectTimer = null;
    this.heartbeat = null;
    this._onMessage = null;
    this._onStatus = null;
    this._usingPath = null;
  }

  // ----- REST -----
  async connectSensor(deviceId) {
    if (!deviceId) throw new Error('connectSensor: deviceId is required');
    const res = await fetch(`${API_BASE}/realtime/connect/${encodeURIComponent(deviceId)}`, { method: 'POST' });
    if (!res.ok) throw new Error(`connectSensor failed: ${res.status} ${await res.text().catch(()=> '')}`);
    return res.json();
  }

  async getSessionsWindowFlexible({ username, deviceId, hours = 12 }) {
    // 백엔드 라우트가 환경마다 다를 수 있어, 가능한 패턴을 순차 시도
    const tries = [];

    if (username) {
      tries.push(`${API_BASE}/realtime/sessions/${encodeURIComponent(username)}/window?hours=${hours}`);
      tries.push(`${API_BASE}/realtime/sessions/window?username=${encodeURIComponent(username)}&hours=${hours}`);
    }
    if (deviceId) {
      tries.push(`${API_BASE}/realtime/sessions/${encodeURIComponent(deviceId)}/window?hours=${hours}`);
      tries.push(`${API_BASE}/realtime/sessions/window?device_id=${encodeURIComponent(deviceId)}&hours=${hours}`);
    }

    // 마지막 안전망: 매우 구형 형태
    tries.push(`${API_BASE}/realtime/sessions/window?hours=${hours}`);

    let lastErr = null;
    for (const url of tries) {
      try {
        const r = await fetch(url);
        if (r.ok) return r.json();
        lastErr = new Error(`getSessionsWindow failed: ${r.status} ${await r.text().catch(()=> '')}`);
        if (r.status !== 404) throw lastErr; // 404만 넘어가며 다음 후보를 시도
      } catch (e) {
        lastErr = e;
      }
    }
    throw lastErr || new Error('getSessionsWindow: no route matched');
  }

  async getLatest(deviceId) {
    if (!deviceId) throw new Error('getLatest: deviceId is required');
    const r = await fetch(`${API_BASE}/realtime/latest/${encodeURIComponent(deviceId)}`);
    if (!r.ok) throw new Error(`getLatest failed: ${r.status} ${await r.text().catch(()=> '')}`);
    return r.json();
  }

  // ----- WebSocket -----
  connect(onMessage, onStatus) {
    this._onMessage = onMessage;
    this._onStatus = onStatus;
    this._open(WS_PRIMARY, false);
    // 컨트롤러 반환 (컴포넌트에서 close 호출할 수 있게)
    return { close: () => this.disconnect(), get path() { return this._usingPath; } };
  }

  _open(path, isFallback) {
    if (this.ws) return;
    this._usingPath = path;

    let sock;
    try { sock = new WebSocket(wsURL(path)); }
    catch (e) {
      if (!isFallback) return this._open(WS_FALLBACK, true);
      this._notify('error'); return;
    }
    this.ws = sock;

    sock.onopen = () => {
      this._notify('connected');
      this.heartbeat = setInterval(() => { try { this.ws?.send('ping'); } catch {} }, 25000);
    };
    sock.onmessage = (evt) => {
      try { const msg = typeof evt.data === 'string' ? JSON.parse(evt.data) : evt.data; this._onMessage?.(msg); }
      catch { /* ping/pong 등 무시 */ }
    };
    sock.onerror = () => this._notify('error');
    sock.onclose = () => {
      this._notify('disconnected');
      if (this.heartbeat) clearInterval(this.heartbeat);
      this.ws = null;
      if (!isFallback && this._usingPath === WS_PRIMARY) return this._open(WS_FALLBACK, true);
      this.reconnectTimer = setTimeout(() => this._open(this._usingPath, isFallback), 1500);
    };
  }

  _notify(s) { try { this._onStatus?.(s); } catch {} }

  disconnect() {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer);
    if (this.heartbeat) clearInterval(this.heartbeat);
    try { this.ws?.close(); } catch {}
    this.ws = null;
  }
}

// default + named 모두 제공 (호환)
const instance = new RealtimeService();
export default instance;
export const connectSensor = (...a) => instance.connectSensor(...a);
export const getSessionsWindowFlexible = (...a) => instance.getSessionsWindowFlexible(...a);
export const getLatest = (...a) => instance.getLatest(...a);
export const connect = (...a) => instance.connect(...a);
export const disconnect = (...a) => instance.disconnect(...a);
