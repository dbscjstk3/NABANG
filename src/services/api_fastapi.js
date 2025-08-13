// src/services/api_fastapi.js
// FastAPI 집중력 타임시리즈를 가져와서 "세션"으로 가공 + WebSocket 라이브 수신

const BASE_URL = 'https://i13a101.p.ssafy.io/api/fastapi'
const WS_URL = 'wss://i13a101.p.ssafy.io/api/fastapi/realtime/ws'

/** 공통 fetch (타임아웃 포함) */
async function fetchJSON(url, opts = {}, timeoutMs = 10000) {
  const ctrl = new AbortController()
  const t = setTimeout(() => ctrl.abort(), timeoutMs)
  try {
    const res = await fetch(url, { ...opts, signal: ctrl.signal })
    if (!res.ok) {
      const text = await res.text().catch(() => '')
      throw new Error(`HTTP ${res.status} ${res.statusText} :: ${text}`)
    }
    return await res.json()
  } finally {
    clearTimeout(t)
  }
}

/**
 * 타임시리즈 가져오기 (집중력만)
 * - API가 fill 파라미터를 지원하면 fill=prev로 요청 (지원 안해도 무방)
 * - 반환 예: { points: [{ t: '2025-08-13T11:12:00+09:00', concentration: 7.5|null }, ...] }
 */
async function getTimeseries(deviceId, { hours = 12, fill = 'prev' } = {}) {
  const u = new URL(`${BASE_URL}/realtime/timeseries/${encodeURIComponent(deviceId)}`)
  u.searchParams.set('hours', String(hours))
  // 백엔드가 이 이름을 metric/metrics로 다룰 수도 있어서 두 가지를 함께 넘겨둔다 (백엔드가 무시해도 OK)
  u.searchParams.set('metric', 'concentration')
  u.searchParams.set('metrics', 'concentration')
  if (fill) u.searchParams.set('fill', fill)

  const data = await fetchJSON(u.toString())
  return data
}

/**
 * 타임시리즈 → 세션 파생
 * - 연속 구간(분 단위) 중 concentration>0 인 구간을 세션으로 묶음
 * - avg_concentration: 0~10 범위
 * - minutes: 세션 총 분
 */
function deriveSessionsFromPoints(points, {
  minThreshold = 0.01,   // 0보다 조금만 커도 "공부중"으로 간주
  minSessionMin = 2      // 너무 짧은 구간은 버림(2분 미만)
} = {}) {
  const sessions = []
  let cur = null // {startIdx, sum, cnt}

  const safeNum = (v) => {
    const n = Number(v)
    return Number.isFinite(n) ? n : null
  }

  for (let i = 0; i < (points?.length || 0); i++) {
    const p = points[i]
    const v = safeNum(p?.concentration)
    const tStr = p?.t
    // null/NaN 처리
    const active = v != null && v > minThreshold

    if (active) {
      if (!cur) {
        cur = { startIdx: i, sum: 0, cnt: 0 }
      }
      cur.sum += v
      cur.cnt += 1
    } else {
      if (cur) {
        // 세션 종료
        const start = new Date(points[cur.startIdx].t)
        const end = new Date(points[i - 1].t)
        const minutes = (i - cur.startIdx) // 1분 간격 전제
        if (minutes >= minSessionMin) {
          sessions.push({
            start: start.toISOString(),
            end: end.toISOString(),
            minutes,
            avg_concentration: cur.sum / cur.cnt, // 0~10
          })
        }
        cur = null
      }
    }
  }
  // 마지막이 진행 중이면 마무리
  if (cur) {
    const start = new Date(points[cur.startIdx].t)
    const end = new Date(points[points.length - 1].t)
    const minutes = (points.length - cur.startIdx)
    if (minutes >= minSessionMin) {
      sessions.push({
        start: start.toISOString(),
        end: end.toISOString(),
        minutes,
        avg_concentration: cur.sum / cur.cnt,
      })
    }
  }

  return sessions
}

/**
 * (프론트 컴포넌트에서 사용) 시간 창 단위 세션 요약
 * 반환: { sessions: [...], from_kst, to_kst }
 */
async function getSessionsWindow(deviceId, hours = 12) {
  const ts = await getTimeseries(deviceId, { hours, fill: 'prev' })
  const points = Array.isArray(ts?.points) ? ts.points : []
  const sessions = deriveSessionsFromPoints(points)
  return {
    sessions,
    from_kst: ts?.from_kst,
    to_kst: ts?.to_kst,
  }
}

/**
 * WebSocket 연결
 * - 서버에서 브로드캐스트로 센서/집중력 샘플이 오면 handleMessage에 그대로 전달
 * - 연결 상태를 handleStatus('connected'|'disconnected'|'error')로 알림
 * - 자동 재연결(지수 백오프, 최대 20초)
 */
function connect(handleMessage, handleStatus, { deviceId } = {}) {
  let ws = null
  let closed = false
  let retry = 0

  const openWS = () => {
    if (closed) return
    // 필요 시 쿼리스트링으로 device_id 힌트를 제공 (서버가 사용하지 않아도 무방)
    const url = `${WS_URL}?device_id=${encodeURIComponent(deviceId || '')}`
    ws = new WebSocket(url)

    ws.onopen = () => {
      retry = 0
      handleStatus && handleStatus('connected')
    }

    ws.onmessage = (ev) => {
      let msg = null
      try { msg = JSON.parse(ev.data) } catch { msg = ev.data }
      handleMessage && handleMessage(msg)
    }

    ws.onerror = () => {
      handleStatus && handleStatus('error')
    }

    ws.onclose = () => {
      if (closed) return
      handleStatus && handleStatus('disconnected')
      // 재시도
      retry += 1
      const backoff = Math.min(20000, 500 * 2 ** retry) // 최대 20s
      setTimeout(openWS, backoff)
    }
  }

  openWS()

  return {
    close() {
      closed = true
      try { ws && ws.close() } catch {}
      handleStatus && handleStatus('off')
    }
  }
}

export default {
  getTimeseries,
  getSessionsWindow,
  connect,
}