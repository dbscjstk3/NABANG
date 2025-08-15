<template>
  <svg
    :width="width"
    :height="height"
    :viewBox="`0 0 ${width} ${height}`"
    xmlns="http://www.w3.org/2000/svg"
    preserveAspectRatio="none"
  >
    <defs>
      <!-- soft orange fill -->
      <linearGradient :id="gradId" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-opacity="0.35" stop-color="#f59e0b" />
        <stop offset="100%" stop-opacity="0.05" stop-color="#f59e0b" />
      </linearGradient>
      <style>
        .grid { stroke: #e5e7eb; stroke-width: 1; opacity: .8 }
        .axis { fill: #6b7280; font-size: 10px }
        .line { stroke: #ef6c4d; stroke-width: 2; fill: none }
        .area { fill: url(#grad); }
      </style>
    </defs>

    <!-- horizontal grid -->
    <g v-for="(gy, i) in yGridYs" :key="'gy'+i">
      <line class="grid" :x1="ml" :x2="width-mr" :y1="gy" :y2="gy" />
    </g>

    <!-- vertical grid (every 2h) -->
    <g v-for="(gx, i) in xGridXs" :key="'gx'+i">
      <line class="grid" :x1="gx" :x2="gx" :y1="mt" :y2="height-mb" />
    </g>

    <!-- area + line for each contiguous segment -->
    <g v-for="(seg, i) in segments" :key="'seg'+i">
      <path class="area" :d="seg.areaPath" :fill="`url(#${gradId})`" />
      <path class="line" :d="seg.linePath" />
    </g>

    <!-- y-axis labels -->
    <g class="axis">
      <text v-for="(gy, i) in yGridYs" :key="'yL'+i" :x="4" :y="gy-2">{{ yTickLabels[i] }}</text>
    </g>

    <!-- x-axis labels -->
    <g class="axis" text-anchor="middle">
      <text v-for="(gx, i) in xGridXs" :key="'xL'+i" :x="gx" :y="height-4">
        {{ formatHour(xTicks[i]) }}
      </text>
    </g>
  </svg>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  // [{ t: Date|ISO, y: 0..100 }]  — 공부한 '분'만 들어와요
  data: { type: Array, default: () => [] },
  start: { type: [String, Date], default: null },   // 윈도우 시작
  end:   { type: [String, Date], default: null },   // 윈도우 끝
  width: { type: Number, default: 600 },
  height:{ type: Number, default: 260 },
  margin: { type: Object, default: () => ({ top: 16, right: 12, bottom: 22, left: 36 }) }
})

const gradId = 'grad' + Math.random().toString(36).slice(2,8)

// margins
const ml = computed(() => props.margin.left)
const mr = computed(() => props.margin.right)
const mt = computed(() => props.margin.top)
const mb = computed(() => props.margin.bottom)

// domain
const xStart = computed(() => props.start ? new Date(props.start) : (props.data[0] ? new Date(props.data[0].t) : new Date()))
const xEnd   = computed(() => props.end ? new Date(props.end) : (props.data.length ? new Date(props.data[props.data.length-1].t) : new Date()))
const xSpan  = computed(() => Math.max(1, (+xEnd.value) - (+xStart.value)))

// scales
const xScale = (tMs) => {
  const x0 = ml.value, x1 = props.width - mr.value
  return x0 + ((tMs - (+xStart.value)) / xSpan.value) * (x1 - x0)
}
const yScale = (v) => {
  const y0 = props.height - mb.value, y1 = mt.value
  const vv = Math.max(0, Math.min(100, v ?? 0))
  return y0 - (vv/100) * (y0 - y1)
}

// sanitize and sort
const clean = computed(() => {
  return (props.data || [])
    .filter(d => d && d.t != null && d.y != null)
    .map(d => ({ t: new Date(d.t), y: +d.y }))
    .sort((a,b) => a.t - b.t)
})

// build contiguous minute segments (gap > 1min -> new segment)
const segments = computed(() => {
  const out = []
  let cur = []
  for (let i=0;i<clean.value.length;i++) {
    const d = clean.value[i]
    if (!cur.length) { cur.push(d); continue }
    const prev = cur[cur.length-1]
    const diffMin = (d.t - prev.t) / 60000
    if (diffMin > 1.1) {   // gap -> flush
      out.push(cur); cur = [d]
    } else {
      cur.push(d)
    }
  }
  if (cur.length) out.push(cur)

  return out.map(seg => {
    const linePath = buildLinePath(seg)
    const areaPath = buildAreaPath(seg)
    return { linePath, areaPath }
  })
})

const width = props.width
const height = props.height
const margin = { top: 10, right: 30, bottom: 40, left: 60 } // top과 left 마진을 늘려서 그래프와 라벨 공간 확보

// 데이터를 시간 순서대로 정렬
const sortedData = computed(() => {
  return props.data.sort((a, b) => a.hour - b.hour)
})

const values = computed(() => sortedData.value.flatMap(d => [d.low, d.high]))
const yMin = 0
const yMax = 100

// 스케일 함수들
const x = (i) => {
  const innerW = width - margin.left - margin.right
  // 그래프 간격을 좁히기 위해 패딩 추가
  const padding = 40 // 양쪽에 20씩 패딩
  const availableWidth = innerW - padding
  const step = availableWidth / (sortedData.value.length - 1)
  return margin.left + 20 + i * step // 20px 오른쪽으로 이동
}
const y = (v) => {
  const innerH = height - margin.top - margin.bottom
  // 0~100 범위를 그래프 높이에 매핑 (0이 아래쪽, 100이 위쪽)
  const t = Math.max(0, Math.min(1, v / 100)) // 0~1 범위로 클램핑
  return height - margin.bottom - t * innerH
}

// X축 라벨을 시간으로 변경 (24시간일 때는 시간만 표시)
function fmtHour(hour) {
  // 24시간일 때는 시간만 표시, 그 외에는 시:분 형식
  if (props.hours >= 24) {
    return `${hour}`
  } else {
    return `${hour}:00`
  }
}

const xTicks = computed(() => {
  // 정렬된 데이터의 각 항목에 대해 시간 라벨 생성
  return sortedData.value.map((item, idx) => ({ 
    idx, 
    label: fmtHour(item.hour) 
  }))
})

// Y축 눈금 (0, 25, 50, 75, 100)
const yTicks = computed(() => {
  return [0, 25, 50, 75, 100].map(value => ({ value }))
})

function formatHour(d) {
  if (!(d instanceof Date)) d = new Date(d)
  const h = d.getHours()
  return `${String(h).padStart(2,'0')}:00`
}
</script>

<style scoped>
.grid { stroke: #e5e7eb; stroke-width: 1; opacity: .8 }
.axis { fill: #6b7280; font-size: 10px }
.line { stroke: #ef6c4d; stroke-width: 2; fill: none }
.area { /* fill via :fill binding */ }
</style>