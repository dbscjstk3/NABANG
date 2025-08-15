<template>
    <svg
      :width="width"
      :height="height"
      :viewBox="`0 0 ${width} ${height}`"
      xmlns="http://www.w3.org/2000/svg"
      preserveAspectRatio="none"
    >
      <defs>
        <!-- 연보라(바닥~최저) -->
        <linearGradient :id="idLow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%"  stop-color="#a78bfa" stop-opacity="0.25"/>
          <stop offset="100%" stop-color="#a78bfa" stop-opacity="0.05"/>
        </linearGradient>
        <!-- 연주황(최저~최고) -->
        <linearGradient :id="idBand" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%"  stop-color="#f59e0b" stop-opacity="0.20"/>
          <stop offset="100%" stop-color="#f59e0b" stop-opacity="0.10"/>
        </linearGradient>
      </defs>
  
      <!-- grid -->
      <g v-for="(yPix,i) in yGrid" :key="'gy'+i">
        <line class="grid" :x1="ml" :x2="width-mr" :y1="yPix" :y2="yPix"/>
      </g>
  
      <!-- 보라~주황 사이 밴드 면적 -->
      <path v-if="bandPath" :d="bandPath" :fill="`url(#${idBand})`" />
  
      <!-- 보라(최저) 아래 면적 -->
      <path v-if="lowAreaPath" :d="lowAreaPath" :fill="`url(#${idLow})`" />
  
      <!-- 최저선(보라) -->
      <path v-if="lowLinePath" :d="lowLinePath" class="low-line"/>
  
      <!-- 최고선(주황) -->
      <path v-if="highLinePath" :d="highLinePath" class="high-line"/>
  
      <!-- x축/라벨 -->
      <line :x1="ml" :x2="width-mr" :y1="height-mb" :y2="height-mb" class="axis-line"/>
      <g class="axis-ticks" text-anchor="middle">
        <text v-for="(t,i) in xTicks" :key="'xt'+i" :x="x(+t)" :y="height-mb+16">
          {{ formatTick(t) }}
        </text>
        <!-- 가장 오른쪽 NOW -->
        <text :x="x(+endTs)" :y="height-mb+16" class="now">지금</text>
      </g>
  
      <!-- 최근 한 점만 퍼센트 라벨 (최고값 기준) -->
      <g v-if="last">
        <circle :cx="x(+last.t)" :cy="y(last.high)" r="3" fill="#f59e0b"/>
        <text :x="x(+last.t)+6" :y="y(last.high)-8" class="last-label">
          {{ Math.round(last.high) }}%
        </text>
      </g>
    </svg>
  </template>
  
  <script setup>
  import { computed } from 'vue'
  
  const props = defineProps({
    /** 데이터: [{ t: Date|ISO|ms, low:0..100, high:0..100 }, ...]  (시간 오름차순) */
    data: { type: Array, default: () => [] },
    /** 창 범위: 끝=end(기본=현재), 시작=start(미지정 시 data/창에서 계산) */
    start: { type: [String, Number, Date], default: null },
    end:   { type: [String, Number, Date], default: null },
    width: { type: Number, default: 720 },
    height:{ type: Number, default: 320 },
    margin:{ type: Object, default: () => ({ top: 16, right: 16, bottom: 28, left: 44 }) },
  })
  
  const id = Math.random().toString(36).slice(2,8)
  const idLow  = `low-${id}`
  const idBand = `band-${id}`
  
  const ml = computed(()=>props.margin.left)
  const mr = computed(()=>props.margin.right)
  const mt = computed(()=>props.margin.top)
  const mb = computed(()=>props.margin.bottom)
  
  const norm = (t)=> (t instanceof Date? +t : typeof t==='string'? +new Date(t) : +t)
  
  const clean = computed(()=> (props.data||[])
    .map(d=>({ t:norm(d.t), low:clamp(d.low), high:clamp(d.high) }))
    .filter(d=>Number.isFinite(d.t))
    .map(d=> d.low > d.high ? ({...d, low:d.high, high:d.low}) : d)
    .sort((a,b)=>a.t-b.t)
  )
  function clamp(v){ const n=+v; return Math.max(0, Math.min(100, Number.isFinite(n)? n:0)) }
  
  const endTs   = computed(()=> props.end ? norm(props.end) : (clean.value.at(-1)?.t ?? Date.now()))
  const startTs = computed(()=> props.start ? norm(props.start) : (clean.value[0]?.t ?? (endTs.value-3*3600e3)))
  const span    = computed(()=> Math.max(1, endTs.value - startTs.value))
  
  const x = (t)=> {
    const x0 = ml.value, x1 = props.width - mr.value
    return x0 + ((t - startTs.value) / span.value) * (x1 - x0)
  }
  const y = (v)=> {
    const y0 = props.height - mb.value, y1 = mt.value
    return y0 - (clamp(v)/100) * (y0 - y1)
  }
  
  /* ====== Paths ====== */
  // line builders
  function linePath(arr, accessor){
    if (!arr.length) return ''
    let d = `M ${x(arr[0].t)} ${y(accessor(arr[0]))}`
    for (let i=1;i<arr.length;i++){
      d += ` L ${x(arr[i].t)} ${y(accessor(arr[i]))}`
    }
    return d
  }
  
  // area under low: (low line) + bottom
  const lowAreaPath = computed(()=>{
    const a = clean.value
    if (!a.length) return ''
    let d = `M ${x(a[0].t)} ${y(a[0].low)}`
    for (let i=1;i<a.length;i++) d += ` L ${x(a[i].t)} ${y(a[i].low)}`
    // close to bottom
    d += ` L ${x(a.at(-1).t)} ${y(0)} L ${x(a[0].t)} ${y(0)} Z`
    return d
  })
  
  // band between low & high: go along high, back along low (reverse)
  const bandPath = computed(()=>{
    const a = clean.value
    if (!a.length) return ''
    let d = `M ${x(a[0].t)} ${y(a[0].high)}`
    for (let i=1;i<a.length;i++) d += ` L ${x(a[i].t)} ${y(a[i].high)}`
    for (let i=a.length-1;i>=0;i--) d += ` L ${x(a[i].t)} ${y(a[i].low)}`
    return d + ' Z'
  })
  
  const lowLinePath  = computed(()=> linePath(clean.value, d=>d.low))
  const highLinePath = computed(()=> linePath(clean.value, d=>d.high))
  
  /* ====== Ticks ====== */
  const yGrid = computed(()=> [25,50,75].map(y))
  const xTicks = computed(()=>{
    // 12h/24h 모두 보기 좋은 간격 자동: 3~4개
    const slots = 4
    const step = span.value / slots
    return Array.from({length: slots+1}, (_,i)=> startTs.value + i*step)
  })
  function formatTick(t){
    const d = new Date(t)
    const h = String(d.getHours()).padStart(2,'0')
    const m = String(d.getMinutes()).padStart(2,'0')
    return `${h}:${m}`
  }
  
  /* 마지막 점(라벨 표기용) */
  const last = computed(()=> clean.value.at(-1))
  </script>
  
  <style scoped>
  .grid { stroke:#e5e7eb; stroke-width:1; opacity:.8 }
  .axis-line { stroke:#9aa0a6; stroke-width:1 }
  .axis-ticks text { fill:#6b7280; font-size:11px; font-family:system-ui, -apple-system, Segoe UI, Roboto }
  .axis-ticks text.now { font-weight:600 }
  .low-line  { stroke:#7c3aed; stroke-width:2; fill:none }   /* 보라 */
  .high-line { stroke:#f97316; stroke-width:2; fill:none }   /* 주황 */
  .last-label{ fill:#374151; font-size:11px; font-weight:700; font-family:system-ui, -apple-system, Segoe UI, Roboto }
  </style>