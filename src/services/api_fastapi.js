// services/realtimeService.js
const API_BASE_URL = '/api/fastapi';

class RealtimeService {
  async connectSensor(deviceId) {
    if (!deviceId) throw new Error('connectSensor: deviceId is required');

    const res = await fetch(`${API_BASE_URL}/realtime/connect/${encodeURIComponent(deviceId)}`, {
      method: 'POST',
    });
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      throw new Error(`connectSensor failed: ${res.status} ${text}`);
    }
    return res.json();
  }

  async getSessionsWindow(username, hours = 12) {
    if (!username) throw new Error('getSessionsWindow: username is required');

    const url =
      `${API_BASE_URL}/realtime/sessions/` +
      `${encodeURIComponent(username)}/window?hours=${encodeURIComponent(hours)}`;

    const res = await fetch(url);
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      throw new Error(`getSessionsWindow failed: ${res.status} ${text}`);
    }
    return res.json();
  }

  async getLatest(deviceId) {
    if (!deviceId) throw new Error('getLatest: deviceId is required');

    const res = await fetch(
      `${API_BASE_URL}/realtime/latest/${encodeURIComponent(deviceId)}`
    );
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      throw new Error(`getLatest failed: ${res.status} ${text}`);
    }
    return res.json();
  }
}

const realtimeService = new RealtimeService();
export default realtimeService;
