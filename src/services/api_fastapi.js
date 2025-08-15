// src/services/api_fastapi.js
const BASE = 'https://i13a101.p.ssafy.io/api/fastapi'

async function getJSON(url) {
  const r = await fetch(url)
  if (!r.ok) throw new Error(`HTTP ${r.status}`)
  return r.json()
}

// ✅ 세션 API: /realtime/sessions/{device_id}/window 가 정답
async function getSessionsWindow(deviceId, hours = 12) {
  try {
    return await getJSON(`${BASE}/realtime/sessions/${deviceId}/window?hours=${hours}`)
  } catch (e) {
    // 폴백: /realtime/timeseries ... 은 이미 잘 나오고 있으니 그대로 사용
    const ts = await getJSON(
      `${BASE}/realtime/timeseries/${deviceId}?hours=${hours}&fill=prev`
    )
    return buildSessionsFromTimeseries(ts)
  }
}

// timeseries → sessions 폴백 (그대로 사용 가능)
function buildSessionsFromTimeseries(ts) {
  const points = (ts.points || []).map(p => ({
    t: new Date(p.t || p.timestamp || p.time),
    c: typeof p.concentration === 'number' ? p.concentration : null
  }))

  const sessions = []
  let cur = null
  for (const p of points) {
    if (p.c == null) {
      if (cur) { sessions.push(close(cur, cur.last)); cur = null }
      continue
    }
    if (!cur) cur = { start: p.t, last: p.t, sum: 0, cnt: 0 }
    cur.sum += p.c
    cur.cnt += 1
    cur.last = p.t
  }
  if (cur) sessions.push(close(cur, cur.last))

  function close(s, endTime) {
    const minutes = Math.max(1, Math.round((endTime - s.start) / 60000) + 1)
    const avg_concentration = s.cnt ? s.sum / s.cnt : 0
    return {
      start: s.start.toISOString(),
      end: endTime.toISOString(),
      minutes,
      avg_concentration
    }
  }
  return { sessions }
}

// ✅ WebSocket: 백엔드가 /ws (realtime prefix 없음)
function connect(onMessage, onStatus) {
  const wsBase = BASE.replace(/^https:/, 'wss:').replace(/^http:/, 'ws:')
  const wsUrl = `${wsBase}/ws`  // <-- /realtime/ws 아니고 /ws

  const ws = new WebSocket(wsUrl)

  ws.onopen = () => onStatus && onStatus('connected')
  ws.onclose = () => onStatus && onStatus('disconnected')
  ws.onerror = () => onStatus && onStatus('error')
  ws.onmessage = (ev) => {
    let data = ev.data
    try { data = JSON.parse(ev.data) } catch {}
    onMessage && onMessage(data)
  }

  return { close: () => ws.close() }
}

// 일일 요약: [date_from, date_to] (YYYY-MM-DD)
async function getDailySummary(deviceId, { dateFrom, dateTo }) {
  const url = `${BASE}/realtime/daily_summary/${encodeURIComponent(deviceId)}?date_from=${dateFrom}&date_to=${dateTo}`;
  return await getJSON(url);
}

// 기간형 요약 (백엔드 응답: { device_id, from, to, days: [{date, minutes, avg_concentration}] })
async function getDailySummaryRange(deviceId, dateFrom, dateTo) {
  const url = `${BASE}/realtime/daily_summary/${encodeURIComponent(deviceId)}?date_from=${dateFrom}&date_to=${dateTo}&source=mongo`
  return await getJSON(url)
}

// 월 편의 함수: YYYY-MM 기준으로 1일~말일까지 요청
async function getDailySummaryMonth(deviceId, yyyyMM) {
  const [y, m] = yyyyMM.split('-').map(Number)
  const first = new Date(y, m - 1, 1)
  const last  = new Date(y, m, 0) // 말일
  const dateFrom = first.toISOString().slice(0, 10)
  const dateTo   = last.toISOString().slice(0, 10)
  const res = await getDailySummaryRange(deviceId, dateFrom, dateTo)
  return res.days || []
}

// 1분 버킷 시계열 (fill=null 권장: 빈 구간은 그대로 비우기)
async function getTimeseries(deviceId, hours = 12, bucketSec = 60, fill = 'null') {
  const url =
    `${BASE}/realtime/timeseries/${encodeURIComponent(deviceId)}?hours=${hours}` +
    `&bucket_sec=${bucketSec}&fill=${fill}`
  return await getJSON(url)
}

const RealtimeService = {
  getSessionsWindow,
  connect,
  getDailySummary: async (deviceId, { dateFrom, dateTo }) =>
    getDailySummaryRange(deviceId, dateFrom, dateTo),
  getDailySummaryMonth,
  getDailySummaryRange,
  getTimeseries,
}

export default RealtimeService
