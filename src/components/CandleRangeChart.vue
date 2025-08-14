<!-- CandleRangeChart.vue -->
<template>
  <svg :viewBox="`0 0 ${width} ${height}`" class="w-full h-auto">
    <!-- X 축 기준선 -->
    <line
      :x1="margin.left" :x2="width-margin.right"
      :y1="height-margin.bottom" :y2="height-margin.bottom"
      stroke="#9a9a93" stroke-width="1" />

    <!-- X 축 눈금 & 라벨 -->
    <g v-for="(tick, i) in xTicks" :key="'x'+i">
      <line
        :x1="x(tick.idx)" :x2="x(tick.idx)"
        :y1="height-margin.bottom" :y2="height-margin.bottom+6"
        stroke="#9a9a93" stroke-width="1" />
      <text
        :x="x(tick.idx)" :y="height-margin.bottom+22"
        text-anchor="middle" font-size="12" fill="#6b6b6b" font-family="system-ui, -apple-system, Segoe UI, Roboto">
        {{ tick.label }}
      </text>
    </g>

    <!-- 데이터: 최저~최고 수직 라인 (둥근 끝) -->
    <g v-for="(d, i) in sortedData" :key="i">
      <line
        :x1="x(i)" :x2="x(i)"
        :y1="y(d.high)" :y2="y(d.low)"
        stroke="black" stroke-width="10" stroke-linecap="round" />
    </g>
  </svg>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  data: {
    type: Array,
    required: true
  },
  width: {
    type: Number,
    default: 800
  },
  height: {
    type: Number,
    default: 520
  }
})

const width = props.width
const height = props.height
const margin = { top: 20, right: 30, bottom: 50, left: 20 } // left 마진을 56에서 20으로 줄임

// 데이터를 요일 순서대로 정렬 (일요일부터 토요일까지)
const sortedData = computed(() => {
  const dataWithDayOfWeek = props.data.map(item => ({
    ...item,
    dayOfWeek: new Date(item.date).getDay() // 0=일요일, 1=월요일, ..., 6=토요일
  }))
  
  // 요일 순서대로 정렬 (0부터 6까지)
  return dataWithDayOfWeek.sort((a, b) => a.dayOfWeek - b.dayOfWeek)
})

const values = computed(() => sortedData.value.flatMap(d => [d.low, d.high]))
const yMin = computed(() => Math.min(50000, Math.min(...values.value)))
const yMax = computed(() => Math.max(300000, Math.max(...values.value)))

// 스케일 함수들
const x = (i) => {
  const innerW = width - margin.left - margin.right
  const step = innerW / (sortedData.value.length - 1)
  return margin.left + i * step
}
const y = (v) => {
  const innerH = height - margin.top - margin.bottom
  const t = (v - yMin.value) / (yMax.value - yMin.value)
  return height - margin.bottom - t * innerH
}

// X축 라벨을 요일로 변경 (일요일부터 토요일 순서)
function fmtDate(dayOfWeek) {
  const dayNames = ['일', '월', '화', '수', '목', '금', '토']
  return dayNames[dayOfWeek]
}

const xTicks = computed(() => {
  // 정렬된 데이터의 각 항목에 대해 요일 라벨 생성
  return sortedData.value.map((item, idx) => ({ 
    idx, 
    label: fmtDate(item.dayOfWeek) 
  }))
})
</script>

<style scoped>
svg { display:block; }
</style>