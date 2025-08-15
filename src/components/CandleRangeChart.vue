<!-- CandleRangeChart.vue -->
<template>
  <svg :viewBox="`0 0 ${width} ${height}`" class="w-full h-auto">
    <!-- Y 축 기준선 -->
    <line
      :x1="margin.left" :x2="margin.left"
      :y1="margin.top" :y2="height-margin.bottom"
      stroke="#9a9a93" stroke-width="1" />

    <!-- Y 축 눈금 & 라벨 -->
    <g v-for="(tick, i) in yTicks" :key="'y'+i">
      <line
        :x1="margin.left" :x2="margin.left-8"
        :y1="y(tick.value)" :y2="y(tick.value)"
        stroke="#9a9a93" stroke-width="1" />
      <text
        :x="margin.left-20" :y="y(tick.value)+5"
        text-anchor="end" font-size="12" fill="#6b6b6b" font-family="system-ui, -apple-system, Segoe UI, Roboto">
        {{ tick.value }}
      </text>
    </g>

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
        stroke="mediumpurple" stroke-width="10" stroke-linecap="round" />
      
      <!-- 최고 집중도 퍼센트 표시 -->
      <text
        :x="x(i) + 4" :y="y(d.high) - 8"
        text-anchor="middle" font-size="9" font-weight="bold" fill="#6b6b6b" font-family="system-ui, -apple-system, Segoe UI, Roboto">
        {{ d.high }}%
      </text>
      
      <!-- 최저 집중도 퍼센트 표시 -->
      <text
        :x="x(i) + 4" :y="y(d.low) + 16"
        text-anchor="middle" font-size="9" font-weight="bold" fill="#6b6b6b" font-family="system-ui, -apple-system, Segoe UI, Roboto">
        {{ d.low }}%
      </text>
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
  },
  hours: {
    type: Number,
    default: 7
  }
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
</script>

<style scoped>
svg { display:block; }
</style>