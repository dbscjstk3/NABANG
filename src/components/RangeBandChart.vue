<!-- src/components/RangeBandChart.vue -->
<template>
    <svg :width="width" :height="height" :viewBox="`0 0 ${width} ${height}`" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">
      <defs>
        <linearGradient :id="idLow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%"  stop-color="#a78bfa" stop-opacity="0.25"/>
          <stop offset="100%" stop-color="#a78bfa" stop-opacity="0.05"/>
        </linearGradient>
        <linearGradient :id="idBand" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%"  stop-color="#f59e0b" stop-opacity="0.20"/>
          <stop offset="100%" stop-color="#f59e0b" stop-opacity="0.10"/>
        </linearGradient>
      </defs>
  
      <!-- 10% 그리드(연함) -->
      <g v-for="(v,i) in yTicks10" :key="'g10'+i">
        <line class="grid10" :x1="ml" :x2="width-mr" :y1="y(v)" :y2="y(v)"/>
      </g>
      <!-- 20% 그리드(조금 진함) + 왼쪽 라벨 -->
      <g v-for="(v,i) in yTicks20" :key="'g20'+i">
        <line class="grid20" :x1="ml" :x2="width-mr" :y1="y(v)" :y2="y(v)"/>
        <text class="ylabel" :x="ml-10" :y="y(v)+4" text-anchor="end">{{ v }}%</text>
      </g>
  
      <!-- 보라~주황 사이 영역 -->
      <path v-if="bandPath" :d="bandPath" :fill="`url(#${idBand})`"/>
      <!-- 보라 아래 영역 -->
      <path v-if="lowAreaPath" :d="lowAreaPath" :fill="`url(#${idLow})`"/>
  
      <!-- 최저(보라) / 최고(주황) 라인 -->
      <path v-if="lowLinePath"  :d="lowLinePath"  class="low-line"/>
      <path v-if="highLinePath" :d="highLinePath" class="high-line"/>
  
      <!-- X축 기준선만 유지 (Y축 선은 제거) -->
      <line :x1="ml" :x2="width-mr" :y1="height-mb" :y2="height-mb" class="axis-line"/>
  
      <!-- X축 라벨: 마지막만 '지금' -->
      <g class="axis-ticks" text-anchor="middle">
        <text
          v-for="(t,i) in xTicks"
          :key="'xt'+i"
          :x="x(+t)"
          :y="height-mb+16"
        >
          {{ i === xTicks.length - 1 ? '지금' : formatTick(t) }}
        </text>
      </g>
  
      <!-- 가장 최근 포인트의 주황/보라 퍼센트 라벨 -->
      <g v-if="last">
        <!-- 주황(최고) -->
        <circle :cx="x(+last.t)" :cy="y(last.high)" r="3" fill="#f59e0b"/>
        <text :x="x(+last.t)+6" :y="y(last.high)-8" class="label label-orange">
          {{ Math.round(last.high) }}%
        </text>
        <!-- 보라(최저) -->
        <circle :cx="x(+last.t)" :cy="y(last.low)" r="3" fill="#7c3aed"/>
        <text :x="x(+last.t)+6" :y="y(last.low)-8" class="label label-purple">
          {{ Math.round(last.low) }}%
        </text>
      </g>
    </svg>
  </template>
  
  <script setup>
  import { computed } from 'vue'
  const props = defineProps({
    data:   { type: Array,  default: () => [] },       // [{t, low, high}]
    start:  { type: [String, Number, Date], default: null },
    end:    { type: [String, Number, Date], default: null },
    width:  { type: Number, default: 680 },
    height: { type: Number, default: 320 },
    margin: { type: Object, default: () => ({ top:16, right:16, bottom:28, left:44 }) },
  })
  const id = Math.random().toString(36).slice(2,8)
  const idLow  = `low-${id}`, idBand = `band-${id}`
  
  const ml = computed(()=>props.margin.left), mr = computed(()=>props.margin.right)
  const mt = computed(()=>props.margin.top),  mb = computed(()=>props.margin.bottom)
  
  const norm   = (t)=> (t instanceof Date? +t : typeof t==='string'? +new Date(t) : +t)
  const clamp  = v => Math.max(0, Math.min(100, Number.isFinite(+v)? +v : 0))
  const clean  = computed(()=> (props.data||[])
    .map(d=>({ t: norm(d.t), low: clamp(d.low), high: clamp(d.high) }))
    .filter(d=>Number.isFinite(d.t))
    .map(d=> d.low>d.high ? ({...d, low:d.high, high:d.low}) : d)
    .sort((a,b)=>a.t-b.t)
  )
  
  const endTs   = computed(()=> props.end ? norm(props.end) : (clean.value.at(-1)?.t ?? Date.now()))
  const startTs = computed(()=> props.start ? norm(props.start) : (clean.value[0]?.t ?? (endTs.value-12*3600e3))) // 기본 12시간
  const span    = computed(()=> Math.max(1, endTs.value - startTs.value))
  
  const x = (t)=> { const x0=ml.value, x1=props.width-mr.value; return x0 + ((t-startTs.value)/span.value)*(x1-x0) }
  const y = (v)=> { const y0=props.height-mb.value, y1=mt.value; return y0 - (clamp(v)/100)*(y0-y1) }
  
  /* paths */
  const lowAreaPath = computed(()=>{
    const a=clean.value; if(!a.length) return ''
    let d=`M ${x(a[0].t)} ${y(a[0].low)}`; for (let i=1;i<a.length;i++) d+=` L ${x(a[i].t)} ${y(a[i].low)}`
    return d+` L ${x(a.at(-1).t)} ${y(0)} L ${x(a[0].t)} ${y(0)} Z`
  })
  const bandPath = computed(()=>{
    const a=clean.value; if(!a.length) return ''
    let d=`M ${x(a[0].t)} ${y(a[0].high)}`; for (let i=1;i<a.length;i++) d+=` L ${x(a[i].t)} ${y(a[i].high)}`
    for (let i=a.length-1;i>=0;i--) d+=` L ${x(a[i].t)} ${y(a[i].low)}`
    return d+' Z'
  })
  function line(arr, acc){ if(!arr.length) return ''; let d=`M ${x(arr[0].t)} ${y(acc(arr[0]))}`; for(let i=1;i<arr.length;i++) d+=` L ${x(arr[i].t)} ${y(acc(arr[i]))}`; return d }
  const lowLinePath  = computed(()=> line(clean.value, d=>d.low))
  const highLinePath = computed(()=> line(clean.value, d=>d.high))
  
  /* ticks */
  const xTicks = computed(()=>{
    const n=4, step=span.value/n
    return Array.from({length:n+1}, (_,i)=> startTs.value + i*step)
  })
  function formatTick(t){ const d=new Date(+t); return `${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}` }
  
  /* 10% / 20% 눈금 */
  const yTicks10 = computed(()=> Array.from({length:9},(_,i)=> (i+1)*10))  // 10..90
  const yTicks20 = computed(()=> Array.from({length:4},(_,i)=> (i+1)*20))  // 20..80
  
  const last = computed(()=> clean.value.at(-1))
  </script>
  
  <style scoped>
  /* grid */
  .grid10{ stroke:#eff2f6; stroke-width:1 }   /* 가장 연함 (10%) */
  .grid20{ stroke:#e5e7eb; stroke-width:1.2 } /* 20% 조금 진함 */
  
  /* axes */
  .axis-line{ stroke:#cfd4dc; stroke-width:1 }
  .axis-ticks text{ fill:#6b7280; font-size:11px; font-family:system-ui,-apple-system,Segoe UI,Roboto }
  
  /* labels */
  .ylabel{ fill:#94a3b8; font-size:11px; font-family:system-ui,-apple-system,Segoe UI,Roboto }
  
  /* lines & last labels */
  .low-line{  stroke:#7c3aed; stroke-width:2; fill:none }   /* 보라 */
  .high-line{ stroke:#f97316; stroke-width:2; fill:none }   /* 주황 */
  .label{ font-size:11px; font-weight:700; font-family:system-ui,-apple-system,Segoe UI,Roboto; }
  .label-orange{ fill:#334155 }
  .label-purple{ fill:#334155 }
  </style>