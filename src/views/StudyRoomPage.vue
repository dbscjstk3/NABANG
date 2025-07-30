<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <div class="grid lg:grid-cols-3 gap-8">
      <!-- Left Column - User Info -->
      <div class="lg:col-span-1">
        <div class="bg-white rounded-2xl shadow-lg p-6 mb-6">
          <div class="text-center">
            <div class="w-20 h-20 bg-gradient-to-r from-orange-400 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-4">
              <span class="text-white text-3xl">{{ getTierEmoji(user.tier) }}</span>
            </div>
            <h3 class="text-xl font-bold text-gray-800">{{ user.nickname }}</h3>
            <p class="text-orange-600 font-medium">{{ user.tier }}</p>
            <div class="mt-4">
              <div class="bg-gray-200 rounded-full h-3 mb-2">
                <div class="bg-gradient-to-r from-orange-400 to-orange-500 h-3 rounded-full" :style="`width: ${user.expPercent}%`"></div>
              </div>
              <p class="text-sm text-gray-600">경험치 {{ user.exp }}/{{ user.maxExp }}</p>
            </div>
          </div>
          <button class="w-full bg-gradient-to-r from-orange-500 to-orange-600 hover:from-orange-600 hover:to-orange-700 text-white py-4 rounded-xl font-bold text-lg mt-6 transition-all transform hover:scale-105">
            🚀 공부하기
          </button>
        </div>

        <!-- AI Coach -->
        <div class="bg-white rounded-2xl shadow-lg p-6 mb-6">
          <h3 class="text-lg font-bold text-gray-800 mb-4">🤖 AI 학습 코치</h3>
          <button 
            @click="getAIAdvice"
            :disabled="isLoadingAI"
            class="w-full bg-purple-500 hover:bg-purple-600 text-white py-3 rounded-lg font-medium transition-colors disabled:opacity-50"
          >
            {{ isLoadingAI ? '분석 중...' : '학습 조언 받기' }}
          </button>
          <div v-if="aiAdvice" class="mt-4 p-4 bg-purple-50 rounded-lg">
            <p class="text-purple-800 text-sm">{{ aiAdvice }}</p>
          </div>
        </div>

        <!-- Compact Study Calendar -->
        <div class="bg-white rounded-2xl shadow-lg p-4">
          <h3 class="text-lg font-bold text-gray-800 mb-3">📅 학습 캘린더</h3>
          <div class="grid grid-cols-7 gap-1 text-xs">
            <div v-for="day in ['일', '월', '화', '수', '목', '금', '토']" :key="day" class="text-center text-gray-500 py-1 font-medium">
              {{ day }}
            </div>
            <div v-for="date in compactCalendarDates" :key="date.date" class="aspect-square">
              <div class="h-full border rounded p-1 hover:bg-orange-50 transition-colors text-center" :class="date.hasStudy ? 'bg-orange-100 border-orange-300' : 'border-gray-200'">
                <div class="text-xs font-medium text-gray-700">{{ date.day }}</div>
                <div v-if="date.hasStudy" class="text-xs">
                  <div class="text-orange-600">{{ date.studyTime }}h</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Right Column - Statistics -->
      <div class="lg:col-span-2">
        <!-- Daily & Weekly Stats -->
        <div class="grid md:grid-cols-2 gap-6 mb-8">
          <!-- Daily Stats -->
          <div class="bg-white rounded-2xl shadow-lg p-6">
            <h3 class="text-lg font-bold text-gray-800 mb-4">📅 일별 통계</h3>
            <div class="space-y-4">
              <div class="flex justify-between items-center">
                <span class="text-gray-600">오늘 공부시간</span>
                <span class="text-2xl font-bold text-orange-600">{{ dailyStats.studyTime }}시간</span>
              </div>
              <div class="flex justify-between items-center">
                <span class="text-gray-600">목표 공부시간</span>
                <span class="text-lg font-medium text-gray-800">{{ dailyStats.targetTime }}시간</span>
              </div>
              <div class="flex justify-between items-center">
                <span class="text-gray-600">목표 달성률</span>
                <span class="text-lg font-bold" :class="dailyStats.achievement >= 100 ? 'text-green-600' : 'text-orange-600'">
                  {{ dailyStats.achievement }}%
                </span>
              </div>
              <div class="bg-gray-200 rounded-full h-3">
                <div class="bg-gradient-to-r from-orange-400 to-orange-500 h-3 rounded-full" :style="`width: ${Math.min(dailyStats.achievement, 100)}%`"></div>
              </div>
            </div>
          </div>

          <!-- Weekly Stats -->
          <div class="bg-white rounded-2xl shadow-lg p-6">
            <h3 class="text-lg font-bold text-gray-800 mb-4">📊 주간 통계</h3>
            <div class="space-y-4">
              <div class="flex justify-between items-center">
                <span class="text-gray-600">이번주 공부시간</span>
                <span class="text-2xl font-bold text-purple-600">{{ weeklyStats.studyTime }}시간</span>
              </div>
              <div class="flex justify-between items-center">
                <span class="text-gray-600">주간 목표시간</span>
                <span class="text-lg font-medium text-gray-800">{{ weeklyStats.targetTime }}시간</span>
              </div>
              <div class="flex justify-between items-center">
                <span class="text-gray-600">목표 달성률</span>
                <span class="text-lg font-bold" :class="weeklyStats.achievement >= 100 ? 'text-green-600' : 'text-purple-600'">
                  {{ weeklyStats.achievement }}%
                </span>
              </div>
              <div class="bg-gray-200 rounded-full h-3">
                <div class="bg-gradient-to-r from-purple-400 to-purple-500 h-3 rounded-full" :style="`width: ${Math.min(weeklyStats.achievement, 100)}%`"></div>
              </div>
            </div>
          </div>
        </div>

        <!-- Detailed Study Analytics -->
        <div class="bg-white rounded-2xl shadow-lg p-6">
          <h3 class="text-lg font-bold text-gray-800 mb-4">📈 상세 학습 분석</h3>
          <div class="grid md:grid-cols-3 gap-4">
            <div class="text-center p-4 bg-orange-50 rounded-lg">
              <div class="text-2xl font-bold text-orange-600">85%</div>
              <div class="text-sm text-gray-600">평균 집중도</div>
            </div>
            <div class="text-center p-4 bg-purple-50 rounded-lg">
              <div class="text-2xl font-bold text-purple-600">7일</div>
              <div class="text-sm text-gray-600">연속 학습일</div>
            </div>
            <div class="text-center p-4 bg-green-50 rounded-lg">
              <div class="text-2xl font-bold text-green-600">12</div>
              <div class="text-sm text-gray-600">이번달 목표달성</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

defineProps({
  user: Object
})

const isLoadingAI = ref(false)
const aiAdvice = ref('')

const dailyStats = reactive({
  studyTime: 4.5,
  targetTime: 6,
  achievement: 75
})

const weeklyStats = reactive({
  studyTime: 28,
  targetTime: 35,
  achievement: 80
})

// Compact calendar with fewer dates for better visibility
const compactCalendarDates = ref([
  ...Array.from({ length: 21 }, (_, i) => ({
    date: `2024-01-${i + 1}`,
    day: i + 1,
    hasStudy: Math.random() > 0.4,
    studyTime: Math.floor(Math.random() * 7) + 1,
    focus: Math.floor(Math.random() * 40) + 60
  }))
])

const getAIAdvice = async () => {
  isLoadingAI.value = true
  await new Promise(resolve => setTimeout(resolve, 3000))
  
  const advices = [
    '오전 시간대에 집중력이 높아 보입니다. 어려운 과목은 오전에 공부하세요!',
    '주말 공부시간이 부족합니다. 주말에 2시간씩 추가 학습을 권장합니다.',
    '집중도가 70% 이하일 때가 많네요. 25분 공부 후 5분 휴식하는 포모도로 기법을 시도해보세요.',
    '꾸준히 공부하고 계시네요! 현재 패턴을 유지하면서 목표 시간을 조금씩 늘려보세요.'
  ]
  
  aiAdvice.value = advices[Math.floor(Math.random() * advices.length)]
  isLoadingAI.value = false
}

const getTierEmoji = (tier) => {
  const tierEmojis = {
    '알': '🥚',
    '애벌레': '🐛',
    '번데기': '🛡️',
    '나방': '🦋',
    '팅커벨': '🧚'
  }
  return tierEmojis[tier] || '🥚'
}
</script>
