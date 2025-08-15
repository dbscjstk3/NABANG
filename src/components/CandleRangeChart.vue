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
         </defs>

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

     <!-- X 축 라벨 -->
     <g v-for="(tick, i) in xTicks" :key="'x'+i">
       <text
         :x="x(tick.idx)" :y="height-margin.bottom+20"
         text-anchor="middle" font-size="11" fill="#6b6b6b" font-family="system-ui, -apple-system, Segoe UI, Roboto">
         {{ tick.label }}
       </text>
     </g>

    <!-- horizontal grid -->
    <g v-for="(gy, i) in yGridYs" :key="'gy'+i">
      <line class="grid" :x1="ml" :x2="widthMr" :y1="gy" :y2="gy" />
    </g>

    <!-- 데이터: 최저~최고 수직 라인 (둥근 끝) -->
    <g v-for="(d, i) in sortedData" :key="i">
      <line
        :x1="x(i)" :x2="x(i)"
        :y1="y(d.high)" :y2="y(d.low)"
        stroke="mediumpurple" stroke-width="10" stroke-linecap="round" />
      
      <!-- 최고 집중도 퍼센트 표시 -->
      <text
        :x="x(i) + 3" :y="y(d.high) - 12"
        text-anchor="middle" font-size="9" font-weight="bold" fill="#6b6b6b" font-family="system-ui, -apple-system, Segoe UI, Roboto">
        {{ d.high }}%
      </text>
      
      <!-- 최저 집중도 퍼센트 표시 -->
      <text
        :x="x(i) + 2" :y="y(d.low) + 16"
        text-anchor="middle" font-size="9" font-weight="bold" fill="#6b6b6b" font-family="system-ui, -apple-system, Segoe UI, Roboto">
        {{ d.low }}%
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
  width: { type: Number, default: 800 },
  height:{ type: Number, default: 400 },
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
})

const width = props.width
const height = props.height
const margin = { top: 30, right: 30, bottom: 40, left: 60 } // top 마진을 늘려서 100% 라벨이 잘리지 않도록 함

// 더미 데이터 생성 함수
const generateDummyData = (hours = 12) => {
  const data = []
  
  // 현실적인 공부 패턴을 반영한 더미 데이터 생성
  const patterns = {
    // 아침: 점진적 집중도 상승
    morning: { base: 30, variance: 10, trend: 'up' },
    // 오전: 높은 집중도 유지
    forenoon: { base: 75, variance: 8, trend: 'stable' },
    // 점심: 집중도 하락
    lunch: { base: 45, variance: 15, trend: 'down' },
    // 오후: 집중도 회복
    afternoon: { base: 65, variance: 12, trend: 'up' },
    // 저녁: 집중도 하락
    evening: { base: 40, variance: 18, trend: 'down' },
    // 밤: 낮은 집중도
    night: { base: 25, variance: 20, trend: 'down' }
  }
  
  for (let hour = 0; hour < hours; hour++) {
    let pattern
    let timeOfDay
    
    // 시간대별 패턴 선택
    if (hour < 3) {
      pattern = patterns.morning
      timeOfDay = 'morning'
    } else if (hour < 6) {
      pattern = patterns.forenoon
      timeOfDay = 'forenoon'
    } else if (hour < 8) {
      pattern = patterns.lunch
      timeOfDay = 'lunch'
    } else if (hour < 12) {
      pattern = patterns.afternoon
      timeOfDay = 'afternoon'
    } else if (hour < 16) {
      pattern = patterns.evening
      timeOfDay = 'evening'
    } else {
      pattern = patterns.night
      timeOfDay = 'night'
    }
    
    // 시간대별 트렌드 적용
    let baseConcentration = pattern.base
    if (pattern.trend === 'up') {
      baseConcentration += hour * 2 // 시간이 지날수록 집중도 상승
    } else if (pattern.trend === 'down') {
      baseConcentration -= hour * 1.5 // 시간이 지날수록 집중도 하락
    }
    
    // 랜덤 변동 추가
    const randomFactor = (Math.random() - 0.5) * 20
    baseConcentration += randomFactor
    
    // 패턴별 특수 효과
    if (timeOfDay === 'lunch') {
      // 점심시간에는 더 큰 변동
      baseConcentration += (Math.random() - 0.5) * 25
    } else if (timeOfDay === 'night') {
      // 밤시간에는 더 낮은 집중도
      baseConcentration *= 0.7
    }
    
    // 범위 제한
    baseConcentration = Math.max(5, Math.min(95, baseConcentration))
    
    // 최저/최고 집중도 계산
    const variance = pattern.variance + Math.random() * 10
    const low = Math.max(0, baseConcentration - variance)
    const high = Math.min(100, baseConcentration + variance)
    
    // 간헐적 집중도 급상승 (공부 모멘텀)
    const momentum = Math.random() > 0.85 // 15% 확률로 모멘텀 발생
    if (momentum) {
      const boost = 15 + Math.random() * 20
      data.push({
        hour: hour,
        low: Math.round(low),
        high: Math.round(Math.min(100, high + boost))
      })
    } else {
      data.push({
        hour: hour,
        low: Math.round(low),
        high: Math.round(high)
      })
    }
  }
  
  return data
}

// 데이터를 시간 순서대로 정렬 (더미 데이터 포함)
const sortedData = computed(() => {
  let data = props.data
  
  // 데이터가 없거나 빈 배열이면 더미 데이터 생성
  if (!data || data.length === 0) {
    data = generateDummyData(props.hours)
  }
  
  return data.sort((a, b) => a.hour - b.hour)
})

const values = computed(() => sortedData.value.flatMap(d => [d.low, d.high]))
const yMin = 0
const yMax = 100

// Y축 그리드 라인 계산
const yGridYs = computed(() => {
  return [25, 50, 75].map(value => y(value))
})

const widthMr = width - margin.right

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

// X축 라벨을 시간으로 변경 (모든 경우에 시간만 표시)
function fmtHour(hour) {
  return `${hour}`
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
.grid {
  stroke: #e5e7eb;
  stroke-width: 1;
  opacity: 0.8;
}

.axis {
  fill: #6b7280;
  font-size: 10px;
}

.line {
  stroke: #ef6c4d;
  stroke-width: 2;
  fill: none;
}

.area {
  fill: url(#grad);
}
</style>