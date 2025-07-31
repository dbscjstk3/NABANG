<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <div class="grid lg:grid-cols-3 gap-8">
      <!-- Left Column - User Info & Study Button -->
      <div class="lg:col-span-1">
        <!-- User Profile Card -->
        <div class="bg-white rounded-3xl shadow-lg p-8 mb-6 text-center border border-gray-100">
          <div class="w-24 h-24 bg-gradient-to-br from-orange-400 to-orange-500 rounded-full flex items-center justify-center mx-auto mb-4">
            <span class="text-white text-4xl">{{ getTierEmoji(user.tier) }}</span>
          </div>
          <h3 class="text-2xl font-bold text-gray-800 mb-1">{{ user.nickname }}</h3>
          <p class="text-orange-600 font-semibold text-lg mb-4">{{ user.tier }}</p>
          
          <!-- Experience Bar -->
          <div class="mb-6">
            <div class="flex justify-between text-sm text-gray-600 mb-2">
              <span>경험치</span>
              <span>{{ user.exp }}/{{ user.maxExp }}</span>
            </div>
            <div class="bg-gray-100 rounded-full h-4 overflow-hidden">
              <div 
                class="bg-gradient-to-r from-orange-400 to-orange-500 h-4 rounded-full transition-all duration-500" 
                :style="`width: ${user.expPercent}%`"
              ></div>
            </div>
          </div>

          <!-- Study Button -->
          <button 
            @click="toggleStudy"
            class="w-full py-4 rounded-2xl font-bold text-xl mb-4 transition-all transform hover:scale-105 shadow-lg hover:shadow-xl"
            :class="isStudying ? 
              'bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white' : 
              'bg-gradient-to-r from-orange-500 to-orange-600 hover:from-orange-600 hover:to-orange-700 text-white'"
          >
            {{ isStudying ? '공부 중' : '공부하기' }}
          </button>

          <!-- Goal Setting Button -->
          <button 
            @click="showGoalModal = true"
            class="w-full bg-gradient-to-r from-indigo-500 to-indigo-600 hover:from-indigo-600 hover:to-indigo-700 text-white py-3 rounded-2xl font-semibold transition-all transform hover:scale-105 shadow-md hover:shadow-lg"
          >
            목표 시간 설정
          </button>
        </div>

        <!-- AI Learning Coach -->
        <div class="bg-gradient-to-br from-emerald-50 to-emerald-100 rounded-3xl shadow-lg p-6 border border-emerald-200">
          <div class="mb-6">
            <h3 class="text-xl font-bold text-gray-800">AI 학습 코치</h3>
          </div>
          
          <div class="text-center mb-6">
            <div class="w-20 h-20 bg-gradient-to-br from-emerald-500 to-emerald-600 rounded-full flex items-center justify-center mx-auto mb-4 shadow-lg">
              <span class="text-white text-2xl font-bold">AI</span>
            </div>
            <p class="text-gray-700 text-sm leading-relaxed">
              학습 패턴을 분석하여 맞춤형 조언을 제공합니다
            </p>
          </div>

          <button 
            @click="getAIAdvice"
            :disabled="isLoadingAI"
            class="w-full bg-gradient-to-r from-emerald-500 to-emerald-600 hover:from-emerald-600 hover:to-emerald-700 text-white py-4 rounded-2xl font-semibold transition-all transform hover:scale-105 disabled:opacity-50 disabled:transform-none mb-4 shadow-md hover:shadow-lg"
          >
            {{ isLoadingAI ? '분석 중...' : '조언 받기' }}
          </button>

          <div v-if="aiAdvice" class="bg-white rounded-2xl p-4 border border-emerald-200 shadow-sm">
            <div class="flex items-start space-x-3">
              <div class="w-8 h-8 bg-emerald-100 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                <span class="text-emerald-600 text-sm font-bold">AI</span>
              </div>
              <p class="text-gray-700 text-sm leading-relaxed">{{ aiAdvice }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Right Column - Statistics & Calendar -->
      <div class="lg:col-span-2">
        <!-- Daily & Weekly Stats -->
        <div class="grid md:grid-cols-2 gap-6 mb-8">
          <!-- Daily Stats -->
          <div class="bg-white rounded-3xl shadow-lg p-8 border border-gray-100 hover:shadow-xl transition-shadow">
            <div class="flex items-center justify-between mb-6">
              <h3 class="text-xl font-bold text-gray-800">오늘의 학습</h3>
              <div class="w-12 h-12 bg-orange-50 rounded-2xl flex items-center justify-center border border-orange-100">
                <span class="text-orange-600 text-sm font-bold">DAY</span>
              </div>
            </div>
            
            <div class="text-center mb-6">
              <div class="text-4xl font-bold text-orange-600 mb-2">{{ dailyStats.studyTime }}시간</div>
              <div class="text-gray-500">목표: {{ dailyStats.targetTime }}시간</div>
            </div>

            <div class="mb-4">
              <div class="flex justify-between text-sm text-gray-600 mb-2">
                <span>달성률</span>
                <span class="font-semibold" :class="dailyStats.achievement >= 100 ? 'text-green-600' : 'text-orange-600'">
                  {{ dailyStats.achievement }}%
                </span>
              </div>
              <div class="bg-gray-100 rounded-full h-3 overflow-hidden">
                <div 
                  class="bg-gradient-to-r from-orange-400 to-orange-500 h-3 rounded-full transition-all duration-500" 
                  :style="`width: ${Math.min(dailyStats.achievement, 100)}%`"
                ></div>
              </div>
            </div>
          </div>

          <!-- Weekly Stats -->
          <div class="bg-white rounded-3xl shadow-lg p-8 border border-gray-100 hover:shadow-xl transition-shadow">
            <div class="flex items-center justify-between mb-6">
              <h3 class="text-xl font-bold text-gray-800">이번주 학습</h3>
              <div class="w-12 h-12 bg-blue-50 rounded-2xl flex items-center justify-center border border-blue-100">
                <span class="text-blue-600 text-sm font-bold">WEEK</span>
              </div>
            </div>
            
            <div class="text-center mb-6">
              <div class="text-4xl font-bold text-blue-600 mb-2">{{ weeklyStats.studyTime }}시간</div>
              <div class="text-gray-500">목표: {{ weeklyStats.targetTime }}시간</div>
            </div>

            <div class="mb-4">
              <div class="flex justify-between text-sm text-gray-600 mb-2">
                <span>달성률</span>
                <span class="font-semibold" :class="weeklyStats.achievement >= 100 ? 'text-green-600' : 'text-blue-600'">
                  {{ weeklyStats.achievement }}%
                </span>
              </div>
              <div class="bg-gray-100 rounded-full h-3 overflow-hidden">
                <div 
                  class="bg-gradient-to-r from-blue-400 to-blue-500 h-3 rounded-full transition-all duration-500" 
                  :style="`width: ${Math.min(weeklyStats.achievement, 100)}%`"
                ></div>
              </div>
            </div>
          </div>
        </div>

        <!-- Study Calendar - Large Size -->
        <div class="bg-white rounded-3xl shadow-lg p-8 mb-8 border border-gray-100 hover:shadow-xl transition-shadow">
          <div class="flex items-center justify-between mb-8">
            <h3 class="text-2xl font-bold text-gray-800">학습 캘린더</h3>
            <div class="flex items-center space-x-4 text-sm">
              <div class="flex items-center space-x-2">
                <div class="w-4 h-4 bg-orange-400 rounded-full shadow-sm"></div>
                <span class="text-gray-600 font-medium">학습 완료</span>
              </div>
              <div class="flex items-center space-x-2">
                <div class="w-4 h-4 bg-gray-200 rounded-full"></div>
                <span class="text-gray-600 font-medium">학습 없음</span>
              </div>
            </div>
          </div>
          
          <!-- Calendar Grid -->
          <div class="space-y-4">
            <!-- Days of week -->
            <div class="grid grid-cols-7 gap-3 mb-4">
              <div v-for="day in ['일요일', '월요일', '화요일', '수요일', '목요일', '금요일', '토요일']" :key="day" 
                   class="text-center font-bold text-gray-700 py-3 bg-gray-50 rounded-xl border border-gray-100">
                {{ day }}
              </div>
            </div>
            
            <!-- Calendar dates -->
            <div class="grid grid-cols-7 gap-3">
              <div v-for="date in calendarDates" :key="date.date" class="aspect-square">
                <div class="h-full rounded-2xl p-3 hover:shadow-lg transition-all cursor-pointer border-2 flex flex-col justify-between transform hover:scale-105"
                     :class="date.hasStudy ? 'bg-gradient-to-br from-orange-50 to-orange-100 border-orange-200 hover:border-orange-300' : 'bg-gray-50 border-gray-200 hover:border-gray-300 hover:bg-gray-100'">
                  
                  <!-- Date number -->
                  <div class="text-right">
                    <span class="font-bold text-lg" :class="date.hasStudy ? 'text-orange-700' : 'text-gray-500'">
                      {{ date.day }}
                    </span>
                  </div>
                  
                  <!-- Study info -->
                  <div v-if="date.hasStudy" class="space-y-1">
                    <div class="text-xs text-orange-600 font-bold bg-orange-100 px-2 py-1 rounded-full text-center">
                      {{ date.studyTime }}h
                    </div>
                    <div class="text-xs text-blue-600 font-bold bg-blue-100 px-2 py-1 rounded-full text-center">
                      {{ date.focus }}%
                    </div>
                  </div>
                  
                  <!-- Empty state -->
                  <div v-else class="text-xs text-gray-400 text-center font-medium">
                    휴식
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Detailed Analytics with Focus Chart -->
        <div class="bg-white rounded-3xl shadow-lg p-8 border border-gray-100 hover:shadow-xl transition-shadow">
          <h3 class="text-xl font-bold text-gray-800 mb-6">상세 분석</h3>
          
          <!-- Stats Grid -->
          <div class="grid md:grid-cols-3 gap-6 mb-8">
            <div class="text-center p-6 bg-gradient-to-br from-orange-50 to-orange-100 rounded-2xl border border-orange-100 hover:shadow-md transition-shadow">
              <div class="text-3xl font-bold text-orange-600 mb-2">85%</div>
              <div class="text-gray-700 font-medium">평균 집중도</div>
            </div>
            <div class="text-center p-6 bg-gradient-to-br from-blue-50 to-blue-100 rounded-2xl border border-blue-100 hover:shadow-md transition-shadow">
              <div class="text-3xl font-bold text-blue-600 mb-2">7일</div>
              <div class="text-gray-700 font-medium">연속 학습일</div>
            </div>
            <div class="text-center p-6 bg-gradient-to-br from-green-50 to-green-100 rounded-2xl border border-green-100 hover:shadow-md transition-shadow">
              <div class="text-3xl font-bold text-green-600 mb-2">12회</div>
              <div class="text-gray-700 font-medium">목표 달성</div>
            </div>
          </div>

          <!-- Focus Chart Placeholder -->
          <div class="bg-gray-50 rounded-2xl p-6 border border-gray-100 hover:shadow-md transition-shadow">
            <h4 class="text-lg font-bold text-gray-800 mb-4">집중도 그래프</h4>
            <div class="h-48 bg-white rounded-xl border border-gray-200 flex items-center justify-center shadow-sm">
              <span class="text-gray-500 font-medium">집중도 차트가 여기에 표시됩니다</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Study Notification -->
    <div 
      v-if="showNotification" 
      class="fixed inset-0 flex items-center justify-center z-50 pointer-events-none"
    >
      <div 
        class="bg-black bg-opacity-70 text-white px-8 py-6 rounded-2xl shadow-2xl transform transition-all duration-500"
        :class="notificationEnter ? 'opacity-100 scale-100' : 'opacity-0 scale-90'"
      >
        <div class="text-center">
          <div class="text-4xl mb-3">{{ isStudying ? '🚀' : '✅' }}</div>
          <div class="text-2xl font-bold">{{ notificationMessage }}</div>
          <div class="text-sm mt-2 text-gray-300">{{ getCurrentTime() }}</div>
        </div>
      </div>
    </div>

    <!-- Goal Setting Modal -->
    <div v-if="showGoalModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm">
      <div class="bg-white rounded-3xl p-8 max-w-md w-full mx-4 border border-gray-200 shadow-2xl transform transition-all">
        <div class="text-center mb-6">
          <div class="w-16 h-16 bg-gradient-to-br from-indigo-500 to-indigo-600 rounded-full flex items-center justify-center mx-auto mb-4 shadow-lg">
            <span class="text-white text-xl font-bold">목표</span>
          </div>
          <h2 class="text-2xl font-bold text-gray-800">목표 시간 설정</h2>
        </div>

        <div class="space-y-6">
          <!-- Daily Goal -->
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-3">일일 목표 시간</label>
            <div class="flex items-center space-x-4">
              <button 
                @click="adjustGoal('daily', -0.5)"
                class="w-12 h-12 bg-orange-100 hover:bg-orange-200 rounded-full flex items-center justify-center transition-all border border-orange-200 hover:shadow-md transform hover:scale-110"
              >
                <span class="text-orange-600 font-bold text-lg">-</span>
              </button>
              <div class="flex-1 text-center bg-orange-50 rounded-2xl py-4 border border-orange-100">
                <div class="text-3xl font-bold text-orange-600">{{ goalSettings.daily }}시간</div>
              </div>
              <button 
                @click="adjustGoal('daily', 0.5)"
                class="w-12 h-12 bg-orange-100 hover:bg-orange-200 rounded-full flex items-center justify-center transition-all border border-orange-200 hover:shadow-md transform hover:scale-110"
              >
                <span class="text-orange-600 font-bold text-lg">+</span>
              </button>
            </div>
          </div>

          <!-- Weekly Goal -->
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-3">주간 목표 시간</label>
            <div class="flex items-center space-x-4">
              <button 
                @click="adjustGoal('weekly', -1)"
                class="w-12 h-12 bg-blue-100 hover:bg-blue-200 rounded-full flex items-center justify-center transition-all border border-blue-200 hover:shadow-md transform hover:scale-110"
              >
                <span class="text-blue-600 font-bold text-lg">-</span>
              </button>
              <div class="flex-1 text-center bg-blue-50 rounded-2xl py-4 border border-blue-100">
                <div class="text-3xl font-bold text-blue-600">{{ goalSettings.weekly }}시간</div>
              </div>
              <button 
                @click="adjustGoal('weekly', 1)"
                class="w-12 h-12 bg-blue-100 hover:bg-blue-200 rounded-full flex items-center justify-center transition-all border border-blue-200 hover:shadow-md transform hover:scale-110"
              >
                <span class="text-blue-600 font-bold text-lg">+</span>
              </button>
            </div>
          </div>
        </div>

        <div class="flex space-x-4 mt-8">
          <button 
            @click="showGoalModal = false"
            class="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-700 py-3 rounded-2xl font-semibold transition-all border border-gray-200 hover:shadow-md"
          >
            취소
          </button>
          <button 
            @click="saveGoals"
            class="flex-1 bg-gradient-to-r from-indigo-500 to-indigo-600 hover:from-indigo-600 hover:to-indigo-700 text-white py-3 rounded-2xl font-semibold transition-all shadow-md hover:shadow-lg transform hover:scale-105"
          >
            저장
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

// props 제거 - 더 이상 필요 없음
// defineProps({ user: Object })

// 사용자 정보를 직접 관리하거나 localStorage에서 가져오기
const user = reactive({
  nickname: localStorage.getItem('userNickname') || '나방이',
  tier: '번데기',
  exp: 750,
  maxExp: 1000,
  expPercent: 75
})

const isLoadingAI = ref(false)
const aiAdvice = ref('')
const showGoalModal = ref(false)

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

const goalSettings = reactive({
  daily: 6,
  weekly: 35
})

// Large calendar with study time and focus data
const calendarDates = ref([
  ...Array.from({ length: 35 }, (_, i) => ({
    date: `2024-01-${i + 1}`,
    day: i + 1,
    hasStudy: Math.random() > 0.3,
    studyTime: Math.random() > 0.3 ? (Math.random() * 6 + 1).toFixed(1) : 0,
    focus: Math.random() > 0.3 ? Math.floor(Math.random() * 40) + 60 : 0
  }))
])

// 공부 상태 관련 변수
const isStudying = ref(false)
const showNotification = ref(false)
const notificationMessage = ref('')
const notificationEnter = ref(false)
let notificationTimer = null

// 공부 상태 토글 함수
const toggleStudy = () => {
  isStudying.value = !isStudying.value
  
  // 알림 메시지 설정
  notificationMessage.value = isStudying.value ? '공부를 시작합니다!' : '공부를 종료했습니다!'
  
  // 알림 표시
  showNotification.value = true
  
  // 애니메이션을 위한 지연
  setTimeout(() => {
    notificationEnter.value = true
    
    // 5초 후 알림 숨기기
    clearTimeout(notificationTimer)
    notificationTimer = setTimeout(() => {
      notificationEnter.value = false
      
      // 페이드 아웃 후 완전히 제거
      setTimeout(() => {
        showNotification.value = false
      }, 500)
    }, 5000)
  }, 10)
}

// 현재 시간 포맷팅 함수
const getCurrentTime = () => {
  const now = new Date()
  const hours = now.getHours().toString().padStart(2, '0')
  const minutes = now.getMinutes().toString().padStart(2, '0')
  return `${hours}:${minutes}`
}

const getAIAdvice = async () => {
  isLoadingAI.value = true
  await new Promise(resolve => setTimeout(resolve, 3000))
  
  const advices = [
    '오전 시간대에 집중력이 높아 보입니다. 어려운 과목은 오전에 공부하세요!',
    '주말 공부시간이 부족합니다. 주말에 2시간씩 추가 학습을 권장합니다.',
    '집중도가 70% 이하일 때가 많네요. 25분 공부 후 5분 휴식하는 포모도로 기법을 시도해보세요.',
    '꾸준히 공부하고 계시네요! 현재 패턴을 유지하면서 목표 시간을 조금씩 늘려보세요.',
    '최근 3일간 학습 패턴이 일정합니다. 이 리듬을 유지하면서 집중도를 높여보세요.',
    '환경 센서 데이터를 보니 오후 2-4시에 집중도가 떨어집니다. 이 시간에는 가벼운 복습을 추천합니다.'
  ]
  
  aiAdvice.value = advices[Math.floor(Math.random() * advices.length)]
  isLoadingAI.value = false
}

const adjustGoal = (type, amount) => {
  if (type === 'daily') {
    goalSettings.daily = Math.max(0.5, Math.min(12, goalSettings.daily + amount))
  } else if (type === 'weekly') {
    goalSettings.weekly = Math.max(1, Math.min(70, goalSettings.weekly + amount))
  }
}

const saveGoals = () => {
  dailyStats.targetTime = goalSettings.daily
  weeklyStats.targetTime = goalSettings.weekly
  
  // 달성률 재계산
  dailyStats.achievement = Math.round((dailyStats.studyTime / dailyStats.targetTime) * 100)
  weeklyStats.achievement = Math.round((weeklyStats.studyTime / weeklyStats.targetTime) * 100)
  
  showGoalModal.value = false
  console.log('목표 저장됨:', goalSettings)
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
