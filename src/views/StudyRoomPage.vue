<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <div class="grid lg:grid-cols-4 gap-8">
      <!-- Left Column - User Info & Study Button -->
      <div class="lg:col-span-1">
        <!-- User Profile Card -->
        <div class="bg-white rounded-3xl shadow-lg p-5 mb-4 text-center border border-gray-100">
          <div class="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-3">
            <span class="text-white text-4xl">{{ getTierEmoji(user.tierCode) }}</span>
          </div>
          <h3 class="text-xl font-bold text-gray-800 mb-1">{{ user.nickname }}</h3>
          <p class="text-orange-600 font-semibold text-base mb-3">{{ user.tierLabel }}</p>

          <!-- Experience Bar -->
          <div class="mb-6">
            <div class="flex justify-between text-sm text-gray-600 mb-1">
              <span>경험치</span>
              <span>{{ user.exp }}/{{ user.maxExp }}</span>
            </div>
            <div class="bg-purple-100 rounded-full h-4 overflow-hidden">
              <div
                :style="`width: ${user.expPercent}%`"
                class="bg-gradient-to-r from-purple-400 to-purple-500 h-4 rounded-full transition-all duration-500"
              ></div>
            </div>
          </div>

          <!-- Study Button -->
          <button
            :class="isStudying ?
              'bg-gradient-to-r from-purple-500 to-purple-600 hover:from-purple-800 hover:to-purple-900 text-white' :
              'bg-purple-100 border border-purple-600 text-black'"
            class="w-full py-3 rounded-2xl font-bold text-xl mb-4 transition-all transform hover:scale-105 shadow-lg hover:shadow-xl"
            @click="toggleStudy"
          >
            {{ isStudying ? '공부 중' : '공부시작' }}
          </button>
        </div>
        
        <!-- Environment Sensors Section -->
        <div class="bg-white rounded-3xl shadow-lg p-5 mb-4 border border-gray-100">
          <div class="flex items-center justify-between mb-3">
            <h4 class="text-sm font-bold text-gray-800">환경 센서</h4>
            <div class="flex items-center gap-2">
              <span class="text-xs text-gray-500">
                {{ getLastUpdateTime() }}
              </span>
              <div
                :class="{
                  'bg-green-500': sensorStatus === 'connected',
                  'bg-yellow-500': sensorStatus === 'disconnected',
                  'bg-red-500': sensorStatus === 'error' || sensorStatus === 'off'
                }"
                class="w-2 h-2 rounded-full animate-pulse"
              >
              </div>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-2 mb-4">
            <!-- Temperature -->
            <div class="text-center p-2 bg-gray-50 rounded-xl">
              <div class="text-sm mb-1">🌡️</div>
              <div class="text-sm font-bold text-red-600 mb-1">{{ sensorData.temperature }}°C</div>
              <div class="text-xs text-gray-600">온도</div>
            </div>

            <!-- Humidity -->
            <div class="text-center p-2 bg-gray-50 rounded-xl">
              <div class="text-sm mb-1">💧</div>
              <div class="text-sm font-bold text-blue-600 mb-1">{{ sensorData.humidity }}%</div>
              <div class="text-xs text-gray-600">습도</div>
            </div>

            <!-- Illuminance -->
            <div class="text-center p-2 bg-gray-50 rounded-xl">
              <div class="text-sm mb-1">💡</div>
              <div class="text-sm font-bold text-yellow-600 mb-1">{{ sensorData.illuminance }}lx</div>
              <div class="text-xs text-gray-600">조도</div>
            </div>

            <!-- CO2 -->
            <div class="text-center p-2 bg-gray-50 rounded-xl">
              <div class="text-sm mb-1">🌬️</div>
              <div class="text-sm font-bold text-purple-600 mb-1">{{ sensorData.co2}}ppm</div>
              <div class="text-xs text-gray-600">CO2</div>
            </div>
          </div>
          

        </div>
      </div>

      <!-- Right Column (ALL sections stay inside this col-span-2) -->
      <div class="lg:col-span-3">
        <!-- Combined Timeline + Weekly Summary + Sensor Data -->
        <div class="bg-white rounded-3xl shadow-lg p-7 mb-8 border border-gray-100 hover:shadow-xl transition-shadow">
          <div class="grid lg:grid-cols-4 gap-8">
            <!-- Left: 집중도 추이 차트 (3/4 width) -->
            <div class="lg:col-span-3">
              <div class="mb-2">
                <div class="flex items-center justify-between mb-6">
                  <div>
                    <h4 class="text-lg font-bold text-gray-800">12시간 집중도 그래프</h4>
                  </div>
                  <div class="flex items-center space-x-4 text-sm">
                    <div class="flex items-center space-x-2">
                      <div class="w-4 h-4 bg-orange-500 rounded-full shadow-sm"></div>
                      <span class="text-gray-600 font-medium">최고 집중도</span>
                    </div>
                    <div class="flex items-center space-x-2">
                      <div class="w-4 h-4 bg-purple-500 rounded-full shadow-sm"></div>
                      <span class="text-gray-600 font-medium">최저 집중도</span>
                    </div>
                  </div>
                </div>
                
                <div class="w-full">
                  <RangeBandChart
                    :data="rangeData"         
                    :start="chartStart"
                    :end="Date.now()"
                    :width="580"
                    :height="320"
                  />
                </div>
              </div>
            </div>
            
            <!-- Right: 오늘 통계 (1/4 width) -->
            <div class="lg:col-span-1">
              <div class="flex flex-col justify-center h-full space-y-8">   
                <!-- 실시간 집중도 점수 -->
                <div class="text-center p-6 bg-gray-50 rounded-2xl">
                  <div class="text-3xl mb-2">🎯</div>
                  <h5 class="text-sm font-bold text-emerald-800 mb-2">오늘 평균 집중도</h5>
                  <div class="text-2xl font-bold text-emerald-900 mb-1">{{ isNaN(todayAvgConcentration) ? 0 : Math.round(todayAvgConcentration) }}%</div>
                </div>
                <!-- 오늘 공부 시간 -->
                <div class="text-center p-6 bg-gray-50 rounded-2xl">
                  <div class="text-3xl mb-2">⏱️</div>
                  <h5 class="text-sm font-bold text-blue-800 mb-2">오늘 공부 시간</h5>
                  <div class="text-xl font-bold text-blue-900 mb-1">{{ (todayStudyMinutes/60).toFixed(1) }}h</div>
                  <div class="text-xs text-blue-600">총 {{ todayStudyMinutes }}분</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Study Calendar - Large Size -->
        <div class="bg-white rounded-3xl shadow-lg p-8 mb-8 border border-gray-100 hover:shadow-xl transition-shadow">
          <div class="flex items-center justify-between mb-8">
            <div>
              <h3 class="text-2xl font-bold text-gray-800">학습 캘린더</h3>
              <p class="text-gray-500 mt-1">{{ getCurrentMonthYear() }}</p>
            </div>
            <div class="flex items-center space-x-4 text-sm">
              <div class="flex items-center space-x-2">
                <div class="w-4 h-4 bg-purple-400 rounded-full shadow-sm"></div>
                <span class="text-gray-600 font-medium">학습 완료</span>
              </div>
              <div class="flex items-center space-x-2">
                <div class="w-4 h-4 bg-gray-200 rounded-full"></div>
                <span class="text-gray-600 font-medium">학습 없음</span>
              </div>
            </div>
          </div>

          <div class="space-y-4">
            <!-- Days of week -->
            <div class="grid grid-cols-7 gap-3 mb-4">
              <div
                v-for="day in ['일요일','월요일','화요일','수요일','목요일','금요일','토요일']"
                :key="day"
                class="text-center font-bold text-gray-700 py-3 bg-gray-50 rounded-xl border border-gray-100"
              >
                {{ day }}
              </div>
            </div>

            <!-- Calendar dates -->
            <div class="grid grid-cols-7 gap-3">
              <div v-for="date in calendarDates" :key="date.date" class="aspect-square">
                <div
                  :class="[
                    date.isToday ? 'bg-gradient-to-br from-blue-100 to-blue-200 border-blue-400 ring-2 ring-blue-300' :
                    date.isFutureDate ? 'bg-gray-50 border-gray-200 opacity-50' :
                    date.hasStudy ? 'bg-gradient-to-b from-purple-200 to-purple-300 border-purple-200 hover:border-purple-300' :
                    'bg-gray-50 border-gray-200 hover:border-gray-300 hover:bg-gray-100',
                    !date.isCurrentMonth ? 'opacity-40' : ''
                  ]"
                  class="h-full rounded-2xl p-3 hover:shadow-lg transition-all cursor-pointer border-2 flex flex-col justify-start transform hover:scale-105"
                  @click="openDateDetail(date)"
                >
                  <div class="text-right -mt-2">
                    <span
                      :class="[
                        date.isToday ? 'text-blue-700' :
                        date.isFutureDate ? 'text-gray-400' :
                        date.hasStudy ? 'text-purple-600' : 'text-gray-500'
                      ]"
                      class="font-bold text-lg"
                    >
                      {{ date.day }}
                    </span>
                  </div>

                  <div v-if="date.hasStudy" class="space-y-1">
                    <div class="text-xs text-red-500 font-bold px-2 py-1 text-center">
                      {{ date.studyTime }}h
                    </div>
                    <div class="text-xs text-blue-600 font-bold px-2 py-1 text-center">
                      {{ date.focus }}%
                    </div>
                  </div>
                  <div v-else-if="date.isFutureDate" class="text-xs text-gray-300 text-center font-medium">예정</div>
                  <div v-else class="text-xs text-gray-400 text-center font-medium">휴식</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      <!-- /Right Column -->
    </div>

    <!-- Study Notification -->
    <div v-if="showNotification" class="fixed inset-0 flex items-center justify-center z-50 pointer-events-none">
      <div
        :class="notificationEnter ? 'opacity-100 scale-100' : 'opacity-0 scale-90'"
        class="bg-black bg-opacity-70 text-white px-8 py-6 rounded-2xl shadow-2xl transform transition-all duration-500"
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
                class="w-12 h-12 bg-orange-100 hover:bg-orange-200 rounded-full flex items-center justify-center transition-all border border-orange-200 hover:shadow-md transform hover:scale-110"
                @click="adjustGoal('daily', -0.5)"
              >
                <span class="text-orange-600 font-bold text-lg">-</span>
              </button>
              <div class="flex-1 text-center bg-orange-50 rounded-2xl py-4 border border-orange-100">
                <div class="text-3xl font-bold text-orange-600">{{ goalSettings.daily }}시간</div>
              </div>
              <button
                class="w-12 h-12 bg-orange-100 hover:bg-orange-200 rounded-full flex items-center justify-center transition-all border border-orange-200 hover:shadow-md transform hover:scale-110"
                @click="adjustGoal('daily', 0.5)"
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
                class="w-12 h-12 bg-blue-100 hover:bg-blue-200 rounded-full flex items-center justify-center transition-all border border-blue-200 hover:shadow-md transform hover:scale-110"
                @click="adjustGoal('weekly', -1)"
              >
                <span class="text-blue-600 font-bold text-lg">-</span>
              </button>
              <div class="flex-1 text-center bg-blue-50 rounded-2xl py-4 border border-blue-100">
                <div class="text-3xl font-bold text-blue-600">{{ goalSettings.weekly }}시간</div>
              </div>
              <button
                class="w-12 h-12 bg-blue-100 hover:bg-blue-200 rounded-full flex items-center justify-center transition-all border border-blue-200 hover:shadow-md transform hover:scale-110"
                @click="adjustGoal('weekly', 1)"
              >
                <span class="text-blue-600 font-bold text-lg">+</span>
              </button>
            </div>
          </div>
        </div>

        <div class="flex space-x-4 mt-8">
          <button
            class="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-700 py-3 rounded-2xl font-semibold transition-all border border-gray-200 hover:shadow-md"
            @click="showGoalModal = false"
          >
            취소
          </button>
          <button
            class="flex-1 bg-gradient-to-r from-indigo-500 to-indigo-600 hover:from-indigo-600 hover:to-indigo-700 text-white py-3 rounded-2xl font-semibold transition-all shadow-md hover:shadow-lg transform hover:scale-105"
            @click="saveGoals"
          >
            저장
          </button>
        </div>
      </div>
    </div>

    <!-- Floating AI Chat Button -->
    <div v-if="!showChatbot" class="fixed bottom-6 right-6 z-50">
      <!-- Speech bubble -->
      <div class="absolute bottom-20 right-0 bg-purple-600 text-white px-3 py-2 rounded-2xl text-xs font-medium shadow-lg animate-bounce text-center">
        궁금한 내용이 있나요? 💬
        <!-- Arrow pointing down -->
        <div class="absolute top-full right-4 w-0 h-0 border-l-[8px] border-r-[8px] border-t-[8px] border-l-transparent border-r-transparent border-t-purple-600"></div>
      </div>

      <!-- Chat button -->
      <button
        @click="showChatbot = true"
        class="w-16 h-16 bg-gradient-to-br from-purple-500 to-purple-600 hover:from-purple-600 hover:to-purple-700 text-white rounded-full shadow-2xl hover:shadow-3xl transition-all duration-300 transform hover:scale-110 flex items-center justify-center relative"
      >
        <span class="text-2xl">🤖</span>
      </button>
    </div>

    <!-- Floating AI Chat Modal -->
    <div v-if="showChatbot" class="fixed bottom-6 right-6 w-96 h-[40rem] bg-white rounded-3xl shadow-2xl border border-gray-200 z-50 flex flex-col">
      <!-- Chat Header -->
      <div class="flex items-center justify-between p-2 border-b border-gray-200 rounded-t-3xl bg-gradient-to-r from-purple-500 to-purple-600 text-white">
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 bg-white bg-opacity-20 rounded-full flex items-center justify-center">
            <span class="text-lg">🤖</span>
          </div>
          <h3 class="font-bold">AI 학습 코치</h3>
        </div>
        <button
          @click="showChatbot = false"
          class="w-8 h-8 bg-white bg-opacity-20 hover:bg-opacity-30 rounded-full flex items-center justify-center transition-colors"
        >
          <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd"></path>
          </svg>
        </button>
      </div>

      <!-- Chat Messages -->
      <div
        ref="chatMessagesContainer"
        class="flex-1 p-4 overflow-y-auto space-y-3"
      >
        <!-- 초기 메시지 -->
        <div v-if="chatMessages.length === 0" class="text-center text-gray-600 text-sm py-8">
          <div class="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-3">
            <span class="text-purple-600 text-xl">🤖</span>
          </div>
          안녕하세요! 학습에 관해 무엇이든 물어보세요 😊
        </div>

        <!-- 채팅 메시지들 -->
        <div
          v-for="message in chatMessages"
          :key="message.id"
          :class="message.type === 'user' ? 'justify-end' : 'justify-start'"
          class="flex"
        >
          <div
            :class="message.type === 'user'
              ? 'bg-purple-500 text-white'
              : 'bg-gray-100 text-gray-800'"
            class="max-w-xs rounded-2xl px-4 py-3 shadow-sm"
          >
            <div v-if="message.type === 'ai'" class="flex items-center space-x-2 mb-2">
              <div class="w-5 h-5 bg-purple-500 rounded-full flex items-center justify-center">
                <span class="text-white text-xs">AI</span>
              </div>
              <span class="text-xs text-gray-600">코치</span>
            </div>

            <p class="text-sm leading-relaxed whitespace-pre-wrap">{{ message.content }}</p>
            <div
              :class="message.type === 'user' ? 'text-purple-100' : 'text-gray-500'"
              class="text-xs mt-1"
            >
              {{ formatTime(message.timestamp) }}
            </div>
          </div>
        </div>

        <!-- 로딩 메시지 -->
        <div v-if="isLoadingAI" class="flex justify-start">
          <div class="bg-gray-100 rounded-2xl px-4 py-3 shadow-sm">
            <div class="flex items-center space-x-2 mb-2">
              <div class="w-5 h-5 bg-purple-500 rounded-full flex items-center justify-center">
                <span class="text-white text-xs">AI</span>
              </div>
              <span class="text-xs text-gray-600">코치</span>
            </div>
            <div class="flex items-center space-x-2">
              <span class="text-sm text-gray-600">생각 중</span>
              <div class="flex space-x-1">
                <div class="w-1.5 h-1.5 bg-purple-400 rounded-full animate-bounce"></div>
                <div class="w-1.5 h-1.5 bg-purple-400 rounded-full animate-bounce" style="animation-delay: .1s"></div>
                <div class="w-1.5 h-1.5 bg-purple-400 rounded-full animate-bounce" style="animation-delay: .2s"></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Quick Questions -->
      <div class="px-4 pb-2">
        <div class="flex flex-wrap gap-2">
          <button
            v-for="q in quickQuestions.slice(0, 3)"
            :key="q"
            :disabled="isLoadingAI"
            class="bg-purple-50 hover:bg-purple-100 text-purple-700 px-3 py-1 rounded-lg text-xs font-medium transition-colors disabled:opacity-50"
            @click="sendQuickMessage(q)"
          >
            {{ q }}
          </button>
        </div>
      </div>

      <!-- Message Input -->
      <div class="p-4 border-t border-gray-200">
        <div class="flex space-x-2">
          <input
            v-model="newMessage"
            :disabled="isLoadingAI"
            class="flex-1 bg-gray-50 border border-gray-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-400 focus:border-transparent disabled:opacity-50"
            placeholder="메시지를 입력하세요..."
            type="text"
            @keypress.enter="sendMessage"
          />
          <button
            :disabled="isLoadingAI || !newMessage.trim()"
            class="bg-purple-500 hover:bg-purple-600 disabled:bg-gray-300 text-white p-2 rounded-xl transition-colors"
            @click="sendMessage"
          >
            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
              <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z"></path>
            </svg>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, computed } from 'vue'
import AIChatService from '../services/aiChatService.js'
import RealtimeService from '../services/api_fastapi.js' // ✅ 여기로 변경
import RangeBandChart from '../components/RangeBandChart.vue'
import TierService from '../services/tierService.js'

// 집중도 차트
const chartPoints = ref([])
const chartWindowStart = ref(null)
const chartWindowEnd   = ref(null)
const windowHours = ref(12)            // 기본 12h
const chartStart  = computed(() => new Date(Date.now() - windowHours.value * 3600_000))
const rangeData   = ref([])            // [{t, low, high}]
function setWindow(h){ windowHours.value = h; refreshRange(); }

const KST_OFFSET = 9 * 3600 * 1000
function ymdKST(date) {
  const k = new Date(date.getTime() + KST_OFFSET)
  return k.toISOString().slice(0, 10)
}

// == 디바이스 아이디 ==
const deviceId = ref(localStorage.getItem('deviceId') || 'gochi7777')

// === 티어 매핑 ===
const TIER_LABELS = {
  EGG: '알',
  CATERPILLAR: '애벌레',
  PUPA: '번데기',
  MOTH: '나방',
  QUEEN: '팅커벨' // 원래 '팅커벨' 쓰고 싶으면 여기만 바꾸면 됨
}
const TIER_EMOJI = {
  EGG: '🥚',
  CATERPILLAR: '🐛',
  PUPA: '🟠',
  MOTH: '🦋',        // 나방 아이콘이 마땅치 않아 임시로 🦋, 원하면 바꿔줘
  QUEEN: '🧚'        // 또는 🧚
}

function computeMaxExpForTier(code) {
  // 백엔드 룰: <100 EGG, <500 CATERPILLAR, <1500 BUTTERFLY, <3000 MOTH, 그 외 QUEEN
  switch (code) {
    case 'EGG':          return 100
    case 'CATERPILLAR':  return 500   // EGG→CATERPILLAR 경계
    case 'PUPA':         return 1500
    case 'MOTH':         return 3000
    case 'QUEEN':        return 3000  // 최상위: 게이지를 100%로 보이게 하려면 현재 exp 기준 100% 처리
    default:             return 1000
  }
}

// 사용자 정보
const user = reactive({
  nickname: localStorage.getItem('userNickname') || '나방이',
  tierCode: localStorage.getItem('userTier') || 'EGG',     // 백엔드 enum 코드
  tierLabel: TIER_LABELS[localStorage.getItem('userTier')] || '알',
  exp: parseInt(localStorage.getItem('userExp')) || 0,
  maxExp: parseInt(localStorage.getItem('userMaxExp')) || computeMaxExpForTier(localStorage.getItem('userTier') || 'EGG'),
  expPercent: 0,
})
user.expPercent =
  user.maxExp > 0 ? Math.round((user.exp / user.maxExp) * 100) : 0

const isLoadingAI = ref(false)
const aiAdvice = ref('')
const showGoalModal = ref(false)

// 챗봇
const showChatbot = ref(false)
const newMessage = ref('')
const chatMessages = ref([])
const chatMessagesContainer = ref(null)
const quickQuestions = ref([
  '집중력 높이는 방법?',
  '공부 계획 세우기',
  '목표 달성 팁',
  '휴식 시간 관리',
  '동기부여 방법',
  '시간 관리 팁',
])

const dailyStats = reactive({ studyTime: 4.5, targetTime: 6, achievement: 75 })
const weeklyStats = reactive({ studyTime: 28, targetTime: 35, achievement: 80 })
const goalSettings = reactive({ daily: 6, weekly: 35 })

// === 캘린더 (현실적인 더미 데이터) ===
const generateCalendarDates = () => {
  const now = new Date()
  const year = now.getFullYear()
  const month = now.getMonth()
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const firstDayOfWeek = new Date(year, month, 1).getDay()
  const dates = []
  const prevMonth = month === 0 ? 11 : month - 1
  const prevYear = month === 0 ? year - 1 : year
  const daysInPrevMonth = new Date(prevYear, prevMonth + 1, 0).getDate()
  
  // 이전 달 데이터 (더 현실적인 패턴)
  for (let i = firstDayOfWeek - 1; i >= 0; i--) {
    const day = daysInPrevMonth - i
    const hasStudy = Math.random() > 0.6 // 40% 확률로 공부
    dates.push({
      date: `${prevYear}-${String(prevMonth + 1).padStart(2, '0')}-${String(
        day
      ).padStart(2, '0')}`,
      day,
      hasStudy,
      studyTime: hasStudy ? (Math.random() * 4 + 1).toFixed(1) : 0,
      focus: hasStudy ? Math.floor(Math.random() * 30) + 65 : 0,
      isCurrentMonth: false,
    })
  }
  
  const today = now.getDate()
  for (let day = 1; day <= daysInMonth; day++) {
    const isFutureDate = day > today
    const isToday = day === today
    let hasStudy, studyTime, focus
    
    if (isFutureDate) {
      hasStudy = false
      studyTime = 0
      focus = 0
    } else if (isToday) {
      hasStudy = true
      studyTime = dailyStats.studyTime.toString()
      focus = Math.floor(dailyStats.achievement * 0.8 + 20)
    } else {
      // 주말과 평일 구분
      const date = new Date(year, month, day)
      const isWeekend = date.getDay() === 0 || date.getDay() === 6
      
      if (isWeekend) {
        // 주말: 30% 확률로 공부, 짧은 시간
        hasStudy = Math.random() > 0.7
        studyTime = hasStudy ? (Math.random() * 3 + 0.5).toFixed(1) : 0
        focus = hasStudy ? Math.floor(Math.random() * 25) + 70 : 0
      } else {
        // 평일: 70% 확률로 공부, 긴 시간
        hasStudy = Math.random() > 0.3
        studyTime = hasStudy ? (Math.random() * 5 + 2).toFixed(1) : 0
        focus = hasStudy ? Math.floor(Math.random() * 35) + 60 : 0
      }
      
      // 특별한 날 패턴 (시험기간, 프로젝트 등)
      if (day >= 15 && day <= 20) {
        // 시험기간 시뮬레이션
        hasStudy = Math.random() > 0.1 // 90% 확률로 공부
        studyTime = hasStudy ? (Math.random() * 3 + 4).toFixed(1) : 0
        focus = hasStudy ? Math.floor(Math.random() * 20) + 75 : 0
      }
    }
    
    dates.push({
      date: `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(
        2,
        '0'
      )}`,
      day,
      hasStudy,
      studyTime,
      focus,
      isCurrentMonth: true,
      isToday,
      isFutureDate,
    })
  }
  
  const totalCells = 42
  const remaining = totalCells - dates.length
  const nextMonth = month === 11 ? 0 : month + 1
  const nextYear = month === 11 ? year + 1 : year
  for (let day = 1; day <= remaining; day++) {
    dates.push({
      date: `${nextYear}-${String(nextMonth + 1).padStart(2, '0')}-${String(
        day
      ).padStart(2, '0')}`,
      day,
      hasStudy: false,
      studyTime: 0,
      focus: 0,
      isCurrentMonth: false,
      isFutureDate: true,
      isToday: false,
    })
  }
  return dates
}
const calendarDates = ref(generateCalendarDates())
const getCurrentMonthYear = () => {
  const now = new Date()
  return now.toLocaleDateString('ko-KR', { year: 'numeric', month: 'long' })
}

// yyyy-MM 포맷 도우미
function toYYYYMM(d) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  return `${y}-${m}`
}

// 달력 42칸 그리드 생성 (월 데이터 + 앞뒤 채우기)
function buildMonthGrid(baseDate, dailyMap) {
  // baseDate: JS Date (해당 월 아무 날짜)
  const year = baseDate.getFullYear()
  const month = baseDate.getMonth()
  const first = new Date(year, month, 1)
  const last = new Date(year, month + 1, 0)
  const today = new Date()

  const firstDOW = first.getDay() // 0(일)~6(토)
  const daysInMonth = last.getDate()

  const grid = []

  // 앞 공백: 이전 달에서 끌어오기
  const prevLast = new Date(year, month, 0).getDate()
  for (let i = firstDOW - 1; i >= 0; i--) {
    const day = prevLast - i
    const d = new Date(year, month - 1, day)
    grid.push(makeCell(d, dailyMap, { isCurrentMonth: false }))
  }

  // 해당 월 일자
  for (let day = 1; day <= daysInMonth; day++) {
    const d = new Date(year, month, day)
    grid.push(makeCell(d, dailyMap, { isCurrentMonth: true }))
  }

  // 뒤 공백 채워서 42칸
  while (grid.length < 42) {
    const nextDay = grid.length - (firstDOW + daysInMonth) + 1
    const d = new Date(year, month + 1, nextDay)
    grid.push(makeCell(d, dailyMap, { isCurrentMonth: false }))
  }

  // 오늘/미래 플래그 계산
  const todayStr = ymdKST(today)
  grid.forEach(cell => {
    cell.isToday = (cell.date === todayStr)
    cell.isFutureDate = (cell.date > todayStr)
  })

  return grid
}

// 일일 데이터 -> 셀 생성기
function makeCell(dateObj, dailyMap, extra) {
  const dateStr = ymdKST(dateObj)
  const daily = dailyMap.get(dateStr)
  const hasStudy = !!daily && ((daily.minutes ?? 0) > 0)

  // 집중도(0~10)를 %로 보이고 싶다면 ×10
  const focusPct = daily?.avg_concentration != null
    ? Math.round(daily.avg_concentration * 10)
    : 0

  return {
    date: dateStr,
    day: dateObj.getDate(),
    hasStudy,
    studyTime: hasStudy ? (+(daily.minutes || 0) / 60).toFixed(1) : 0,
    focus: hasStudy ? focusPct : 0,
    isCurrentMonth: !!extra.isCurrentMonth,
    isToday: false,
    isFutureDate: false,
  }
}

// 공부 상태 알림
const isStudying = ref(false)
const showNotification = ref(false)
const notificationMessage = ref('')
const notificationEnter = ref(false)
let notificationTimer = null

const openDateDetail = (date) => {
  // 생략(기존 그대로)
}
const closeDateDetail = () => {}

// 공부하기 버튼
const toggleStudy = () => {
  isStudying.value = !isStudying.value
  notificationMessage.value = isStudying.value
    ? '공부를 시작합니다!'
    : '공부를 종료했습니다!'
  showNotification.value = true
  setTimeout(() => {
    notificationEnter.value = true
    clearTimeout(notificationTimer)
    notificationTimer = setTimeout(() => {
      notificationEnter.value = false
      setTimeout(() => {
        showNotification.value = false
      }, 500)
    }, 5000)
  }, 10)
}

const getCurrentTime = () => {
  const now = new Date()
  return `${String(now.getHours()).padStart(2, '0')}:${String(
    now.getMinutes()
  ).padStart(2, '0')}`
}

// 챗봇
const toggleChatbot = () => {
  showChatbot.value = !showChatbot.value
}
const callOpenAI = async (message) => {
  const userContext = {
    dailyStudyTime: `${dailyStats.studyTime}시간`,
    dailyTarget: `${dailyStats.targetTime}시간`,
    weeklyStudyTime: `${weeklyStats.studyTime}시간`,
    focus: `${averageFocus.value}%`,
  }
  const enhanced = AIChatService.enhancePromptForStudy(message, userContext)
  return await AIChatService.sendMessage(enhanced)
}
const sendMessage = async () => {
  if (!newMessage.value.trim() || isLoadingAI.value) return
  const userMessage = newMessage.value.trim()
  const id = Date.now()
  chatMessages.value.push({
    id,
    type: 'user',
    content: userMessage,
    timestamp: new Date(),
  })
  newMessage.value = ''
  scrollToBottom()
  isLoadingAI.value = true
  try {
    const aiResponse = await callOpenAI(userMessage)
    chatMessages.value.push({
      id: id + 1,
      type: 'ai',
      content: aiResponse,
      timestamp: new Date(),
    })
    scrollToBottom()
  } finally {
    isLoadingAI.value = false
  }
}
const sendQuickMessage = (q) => {
  newMessage.value = q
  sendMessage()
}
const formatTime = (d) =>
  `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(
    2,
    '0'
  )}`
const scrollToBottom = () => {
  setTimeout(() => {
    if (chatMessagesContainer.value)
      chatMessagesContainer.value.scrollTop =
        chatMessagesContainer.value.scrollHeight
  }, 100)
}

// 목표 저장
const adjustGoal = (type, amount) => {
  if (type === 'daily')
    goalSettings.daily = Math.max(0.5, Math.min(12, goalSettings.daily + amount))
  if (type === 'weekly')
    goalSettings.weekly = Math.max(1, Math.min(70, goalSettings.weekly + amount))
}
const saveGoals = () => {
  dailyStats.targetTime = goalSettings.daily
  weeklyStats.targetTime = goalSettings.weekly
  dailyStats.achievement = Math.round(
    (dailyStats.studyTime / dailyStats.targetTime) * 100
  )
  weeklyStats.achievement = Math.round(
    (weeklyStats.studyTime / weeklyStats.targetTime) * 100
  )
  showGoalModal.value = false
}

const getTierEmoji = (code) => TIER_EMOJI[code] || '🥚'

// === (핵심) 실시간 센서 데이터 ===
const sensorData = reactive({
  temperature: 0, humidity: 0, illuminance: 0, co2: 0
})
const sensorStatus = ref('disconnected')
const lastUpdate = ref(null)
const getLastUpdateTime = () => {
  if (!lastUpdate.value) return '-- : --'
  const d = lastUpdate.value
  return `${String(d.getHours()).padStart(2, '0')}:${String(
    d.getMinutes()
  ).padStart(2, '0')}`
}
const handleStatus = (st) => {
  if (st === 'connected' && sensorStatus.value !== 'off')
    sensorStatus.value = 'connected'
  if (st === 'error') sensorStatus.value = 'error'
  if (st === 'disconnected' && sensorStatus.value !== 'off')
    sensorStatus.value = 'disconnected'
}

// === 미니 포커스 그래프(placeholder) ===
const miniFocusPoints = ref('')
const miniFocusY = ref([])
const averageFocus = ref(0)
const updateMiniFocusGraph = () => {
  const dates = calendarDates.value.slice(-7)
  miniFocusY.value = dates.map((d) => d.focus)
  miniFocusPoints.value = dates
    .map((_, i) => `${i * 13 + 5},${miniFocusY.value[i]}`)
    .join(' ')
  const sum = miniFocusY.value.reduce((a, b) => a + b, 0)
  averageFocus.value = Math.round(sum / (miniFocusY.value.length || 1))
}
updateMiniFocusGraph()

// === 타임라인(오늘) & 주간 요약 ===
const todayLabel = new Date().toLocaleDateString('ko-KR', {
  month: 'long',
  day: 'numeric',
  weekday: 'short',
})


// 타임라인 표시 데이터
const sessionsToday = ref([]) // {startMin,endMin,avgConc,leftPct,widthPct}
const todayStudyMinutes = ref(0)
const todayAvgConcentration = ref(0)

const nowPct = computed(() => {
  const now = new Date()
  const m = now.getHours() * 60 + now.getMinutes() + now.getSeconds() / 60
  return (m / 1440) * 100
})

// 주간 요약 (더미 → 그대로 유지)
const weekDays = ref([])
const weekStudyMinutes = ref(0)
const weekAvgConcentration = ref(0)

const weekRangeLabel = computed(() => {
  const now = new Date()
  const day = now.getDay()
  const start = new Date(now)
  start.setDate(now.getDate() - day)
  const end = new Date(now)
  end.setDate(start.getDate() + 6)
  const fmt = (d) => d.toLocaleDateString('ko-KR', { month: 'numeric', day: 'numeric' })
  return `${fmt(start)} - ${fmt(end)}`
})
async function fetchWeeklySummary() {
  const now = new Date()
  const day = now.getDay()
  const start = new Date(now)
  start.setDate(now.getDate() - day)
  const tmp = []
  for (let i = 0; i < 7; i++) {
    const d = new Date(start)
    d.setDate(start.getDate() + i)
    tmp.push({
      date: d.toISOString().slice(0, 10),
      label: ['일', '월', '화', '수', '목', '금', '토'][i],
      minutes: 30 + i * 10,
      avgConc: 50 + i * 3,
    })
  }
  applyWeek(tmp)
}
function applyWeek(rows) {
  weekDays.value = rows.map((r) => ({
    ...r,
    barHeight: Math.min(100, Math.round((r.minutes / (60 * 4)) * 100)),
  }))
  weekStudyMinutes.value = rows.reduce((a, b) => a + (b.minutes || 0), 0)
  const concs = rows.map((r) => r.avgConc || 0)
  weekAvgConcentration.value = avg(concs)
}
function avg(arr) {
  if (!arr.length) return 0
  return arr.reduce((a, b) => a + b, 0) / arr.length
}

function getMonthGridRange(year, month /* 0-based */) {
  const first = new Date(year, month, 1)
  const startDow = first.getDay() // 0=일
  const gridStart = new Date(year, month, 1 - startDow)
  const gridEnd = new Date(gridStart)
  gridEnd.setDate(gridStart.getDate() + 41) // 42칸
  const toYMD = (d) => ymdKST(d)
  return { gridStart, gridEnd, fromYMD: toYMD(gridStart), toYMD: toYMD(gridEnd) }
}

// 월 불러와서 calendarDates 채우기 (API 실패해도 그리드는 채움)
async function loadMonthCalendar(baseDate = new Date()) {
  // 1) 현재 달 42칸 그리드(앞·뒤 달 포함)의 실제 날짜 범위 계산
  const { fromYMD, toYMD } = getMonthGridRange(baseDate.getFullYear(), baseDate.getMonth())

  // 2) 기간형 요약 호출
  let days = []
  try {
    const res = await RealtimeService.getDailySummaryRange(deviceId.value, fromYMD, toYMD)
    days = res.days || []
  } catch (_) {
    days = []
  }

  // 3) Map(YYYY-MM-DD -> { minutes, avg_concentration })으로 변환
  const dailyMap = new Map()
  for (const d of days) {
    dailyMap.set(d.date, { minutes: d.minutes, avg_concentration: d.avg_concentration })
  }

  // 4) 월 그리드 채우기
  calendarDates.value = buildMonthGrid(baseDate, dailyMap)

  // 5) 주간 요약 갱신 (같은 데이터 재활용)
  buildWeekFromDaily(dailyMap, new Date())

  // 6) 미니 포커스 그래프 갱신
  updateMiniFocusGraph()
}

function buildWeekFromDaily(byDate, today) {
  const dayIdx = today.getDay()
  const start = new Date(today)
  start.setHours(0, 0, 0, 0)
  start.setDate(today.getDate() - dayIdx)
  const labels = ['일', '월', '화', '수', '목', '금', '토']

  const rows = []
  let totalMin = 0
  const concW = []

  for (let i = 0; i < 7; i++) {
    const d = new Date(start)
    d.setDate(start.getDate() + i)
    const ymd = d.toISOString().slice(0, 10)
    const stat = byDate.get(ymd) || { minutes: 0, avg_concentration: null }
    const minutes = stat.minutes || 0
    rows.push({
      date: ymd,
      label: labels[i],
      minutes,
      avgConc: stat.avg_concentration != null ? Math.round((stat.avg_concentration / 10) * 100) : 0,
    })
    totalMin += minutes
    if (stat.avg_concentration != null && minutes > 0) concW.push({ v: stat.avg_concentration, w: minutes })
  }

  weekDays.value = rows.map((r) => ({
    ...r,
    barHeight: Math.min(100, Math.round((r.minutes / (60 * 4)) * 100)), // 4시간=100%
  }))
  weekStudyMinutes.value = totalMin
  const sumW = concW.reduce((a, b) => a + b.w, 0)
  const sumVW = concW.reduce((a, b) => a + b.v * b.w, 0)
  const avg10 = sumW ? sumVW / sumW : null
  weekAvgConcentration.value = avg10 != null ? Math.round((avg10 / 10) * 100) : 0
}

// API 데이터 → Map(YYYY-MM-DD -> dailyRow)
function toDailyMap(rows) {
  const m = new Map()
  for (const r of rows || []) {
    // 허용 키: date / day / yyyy-mm-dd
    const key = r.date || r.day || r['yyyy-mm-dd']
    if (!key) continue
    m.set(String(key), r)
  }
  return m
}

// ======================
//   실시간 수신 핸들러
// ======================
const handleSensorMessage = (raw) => {
  // 서버에서 이미 JSON으로 주지만, 혹시 문자열일 수도 있으니 방어
  const msg = typeof raw === 'string' ? safeParse(raw) : raw
  if (!msg) return

  // decision 이벤트는 무시
  if (msg._type === 'decision') return

  const dev = String(msg.device_id || '')
  if (dev && String(dev) !== String(deviceId.value)) {
    // 브로드캐스트라면 내 디바이스만 필터
    return
  }

  // 센서 패널 UI
  const s = msg.sensor || {}
  sensorData.temperature = finiteNum(s.tmp) ?? 0
  sensorData.humidity = finiteNum(s.humidity) ?? 0
  sensorData.illuminance = finiteNum(s.illuminance) ?? 0
  sensorData.co2 = finiteNum(s.co2) ?? 0
  lastUpdate.value = new Date()

  // 새 샘플 들어오면 1.5초 디바운스로 세션 API 갱신
  onLiveSampleArrived()
}

function finiteNum(v) {
  const n = Number(v)
  return Number.isFinite(n) ? Number(n.toFixed(2)) : null
}
function safeParse(s) {
  try {
    return JSON.parse(s)
  } catch {
    return null
  }
}

// ========================
//   세션 API로 타임라인 채우기
// ========================
async function fetchSessionsFromAPI(hours) {
  const data = await RealtimeService.getSessionsWindow(deviceId.value, hours)
  let totalMin = 0
  const concList = []

  sessionsToday.value = (data.sessions || []).map((s) => {
    const start = new Date(s.start)
    const end = new Date(s.end)
    const startMin = start.getHours() * 60 + start.getMinutes()
    const endMin = end.getHours() * 60 + end.getMinutes()
    const leftPct = (startMin / 1440) * 100
    const widthPct = ((endMin - startMin) / 1440) * 100

    totalMin += s.minutes || 0

    const avg100 = typeof s.avg_concentration === 'number' ? s.avg_concentration * 10 : 0 // 0~10 -> %

    if (s.avg_concentration != null && s.minutes) concList.push({ val: avg100, w: s.minutes })

    return { startMin, endMin, leftPct, widthPct, avgConc: avg100 }
  })

  const sumW = concList.reduce((a, b) => a + b.w, 0)
  const sumVW = concList.reduce((a, b) => a + b.val * b.w, 0)

  // === 차트 (공부한 분만 반영) ===
  await fetchTimeseriesForChart(windowHours.value)
}

function sessionsToMinutePoints(sessions) {
  const pts = []
  for (const s of sessions || []) {
    const val = (typeof s.avg_concentration === 'number')
      ? Math.round(s.avg_concentration * 10) // 0..10 -> 0..100%
      : null
    if (val == null) continue
    let t = new Date(s.start)
    t.setSeconds(0,0)
    const end = new Date(s.end)
    const endCeil = new Date(Math.ceil(end.getTime() / 60000) * 60000)
    while (t < endCeil) {
      pts.push({ t: new Date(t), y: val })  // 분 단위 포인트
      t = new Date(t.getTime() + 60000)
    }
  }
  pts.sort((a,b) => a.t - b.t)
  return pts
}

async function fetchTimeseriesForChart(hours) {
  const ts = await RealtimeService.getTimeseries(deviceId.value, hours, 60, 'null')
  // 공부 기준: concentration >= 5.0 인 분만 채택
  const pts = []
  for (const p of (ts.points || [])) {
    const c = typeof p.concentration === 'number' ? p.concentration : null
    if (c != null && c >= 5.0) {
      pts.push({ t: p.t, y: Math.round(c * 10) }) // 0~10 -> 0~100%
    }
  }
  chartPoints.value = pts
  chartWindowStart.value = new Date(ts.from_kst)
  chartWindowEnd.value = new Date(ts.to_kst)
}

// 오늘 공부시간
function todayYMDKST() {
  return ymdKST(new Date())
}

// 오늘 평균 집중도
async function fetchTodayFromDailySummary() {
  const ymd = todayYMDKST()
  try {
    // Mongo 사전집계 사용 (이미 api_fastapi.js에서 source=mongo로 설정했으면 동일)
    const res = await RealtimeService.getDailySummaryRange(deviceId.value, ymd, ymd)
    const row = (res.days || [])[0]

    const minutes = row?.minutes ?? 0
    const avg10   = (typeof row?.avg_concentration === 'number') ? row.avg_concentration : null

    // 카드에 반영
    todayStudyMinutes.value = minutes
    todayAvgConcentration.value = avg10 != null ? Math.round(avg10 * 10) : 0  // 0~10 -> %
  } catch (e) {
    // 실패 시 0 처리 (기존 세션 기반 계산으로 fallback 하려면 여기서 유지)
    todayStudyMinutes.value = 0
    todayAvgConcentration.value = 0
  }
}

// timeseries를 받아 5분 버킷으로 low/high 생성 (공부한 분만: conc>=5)
function buildLowHigh(points, bucketMs = 5*60*1000){
  const m = new Map()
  for (const p of points) {
    const t = +new Date(p.t)
    const c = typeof p.concentration === 'number' ? p.concentration : null
    if (c == null || c < 5) continue               // 공부 안 한 분 제외
    const pct = Math.round(c * 10)                 // 0..10 -> 0..100
    const k = Math.floor(t / bucketMs) * bucketMs
    const slot = m.get(k) || { t: k, low: 101, high: -1 }
    slot.low  = Math.min(slot.low,  pct)
    slot.high = Math.max(slot.high, pct)
    m.set(k, slot)
  }
  return [...m.values()]
    .filter(s => s.low !== 101 && s.high !== -1)
    .sort((a,b)=>a.t-b.t)
}

async function refreshRange(){
  const ts = await RealtimeService.getTimeseries(deviceId.value, windowHours.value, 60, 'prev')
  rangeData.value = buildLowHigh(ts.points || [], 5*60*1000)
}

// 디바운스 리페치
let refetchTimer = null
function onLiveSampleArrived() {
  clearTimeout(refetchTimer)
  refetchTimer = setTimeout(async () => {
    fetchSessionsFromAPI(windowHours.value)
    fetchTimeseriesForChart(windowHours.value)
    await fetchTodayFromDailySummary() // ✅ 오늘 카드도 최신화
  }, 1500)
}

async function loadMyTier() {
  try {
    const t = await TierService.getMyTier() // { userId, tier, exPoint, pureStudyTime }
    user.tierCode = t.tier || 'EGG'
    user.tierLabel = TIER_LABELS[user.tierCode] || '알'
    user.exp = Number.isFinite(t.exPoint) ? t.exPoint : 0
    user.maxExp = computeMaxExpForTier(user.tierCode)
    user.expPercent = user.maxExp > 0 ? Math.round(Math.min(100, (user.exp / user.maxExp) * 100)) : 0

    // 로컬 캐시(선택)
    localStorage.setItem('userTier', user.tierCode)
    localStorage.setItem('userExp', String(user.exp))
    localStorage.setItem('userMaxExp', String(user.maxExp))
  } catch (e) {
    console.error('티어 조회 실패', e)
  }
}

// ========================
//   마운트 / 언마운트
// ========================
let wsController = null
onMounted(async () => {
  await loadMyTier()
  fetchWeeklySummary()
  await fetchSessionsFromAPI(windowHours.value)   // 타임라인/차트만 갱신
  await fetchTimeseriesForChart(windowHours.value)
  await fetchTodayFromDailySummary()  
  wsController = RealtimeService.connect(handleSensorMessage, handleStatus, { deviceId: deviceId.value })
  await loadMonthCalendar(new Date())
  updateMiniFocusGraph()
  await refreshRange() // 초기 데이터 생성
})

onUnmounted(() => {
  wsController && wsController.close()
})

// 1분마다 now indicator 리렌더
setInterval(() => {}, 60000)
</script>

