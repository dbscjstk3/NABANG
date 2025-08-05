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

                         <!-- AI 챗봇 -->
        <div class="bg-gradient-to-br from-emerald-50 to-emerald-100 rounded-3xl shadow-lg p-6 border border-emerald-200 mb-6">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-xl font-bold text-gray-800">🤖 AI 학습 코치</h3>
            <button 
              @click="toggleChatbot"
              class="text-emerald-600 hover:text-emerald-700 transition-colors text-xl"
            >
              {{ showChatbot ? '📥' : '💬' }}
            </button>
          </div>
          
          <!-- 축소된 상태 -->
          <div v-if="!showChatbot" class="text-center">
            <div class="w-16 h-16 bg-gradient-to-br from-emerald-500 to-emerald-600 rounded-full flex items-center justify-center mx-auto mb-3 shadow-lg">
              <span class="text-white text-xl font-bold">AI</span>
            </div>
            <p class="text-gray-700 text-sm mb-3">학습에 대해 궁금한 것이 있나요?</p>
            <button 
              @click="showChatbot = true"
              class="bg-emerald-500 hover:bg-emerald-600 text-white px-4 py-2 rounded-xl text-sm font-medium transition-colors"
            >
              채팅 시작하기
            </button>
          </div>

          <!-- 확장된 채팅 상태 -->
          <div v-if="showChatbot" class="space-y-4">
            <!-- 채팅 메시지 영역 -->
            <div 
              ref="chatMessagesContainer"
              class="bg-white rounded-2xl p-4 h-72 overflow-y-auto border border-emerald-200 shadow-sm space-y-3"
            >
              <!-- 초기 메시지 -->
              <div v-if="chatMessages.length === 0" class="text-center text-gray-500 text-sm py-8">
                <div class="w-12 h-12 bg-emerald-100 rounded-full flex items-center justify-center mx-auto mb-2">
                  <span class="text-emerald-600 text-sm font-bold">AI</span>
                </div>
                안녕하세요! 학습에 관해 무엇이든 물어보세요 😊
              </div>
              
              <!-- 채팅 메시지들 -->
              <div 
                v-for="message in chatMessages" 
                :key="message.id"
                class="flex mb-4"
                :class="message.type === 'user' ? 'justify-end' : 'justify-start'"
              >
                <div 
                  class="max-w-xs rounded-2xl px-4 py-3 shadow-sm"
                  :class="message.type === 'user' 
                    ? 'bg-emerald-500 text-white' 
                    : 'bg-gray-100 text-gray-800'"
                >
                  <!-- AI 메시지 헤더 -->
                  <div v-if="message.type === 'ai'" class="flex items-center space-x-2 mb-2">
                    <div class="w-6 h-6 bg-emerald-100 rounded-full flex items-center justify-center">
                      <span class="text-emerald-600 text-xs font-bold">AI</span>
                    </div>
                    <span class="text-xs text-gray-500">코치</span>
                  </div>
                  
                  <p class="text-sm leading-relaxed whitespace-pre-wrap">{{ message.content }}</p>
                  <div 
                    class="text-xs mt-1"
                    :class="message.type === 'user' ? 'text-emerald-100' : 'text-gray-500'"
                  >
                    {{ formatTime(message.timestamp) }}
                  </div>
                </div>
              </div>
              
              <!-- 로딩 메시지 -->
              <div v-if="isLoadingAI" class="flex justify-start mb-4">
                <div class="bg-gray-100 rounded-2xl px-4 py-3 shadow-sm">
                  <div class="flex items-center space-x-2 mb-2">
                    <div class="w-6 h-6 bg-emerald-100 rounded-full flex items-center justify-center">
                      <span class="text-emerald-600 text-xs font-bold">AI</span>
                    </div>
                    <span class="text-xs text-gray-500">코치</span>
                  </div>
                  <div class="flex items-center space-x-2">
                    <span class="text-sm text-gray-600">생각 중</span>
                    <div class="flex space-x-1">
                      <div class="w-2 h-2 bg-emerald-400 rounded-full animate-bounce"></div>
                      <div class="w-2 h-2 bg-emerald-400 rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                      <div class="w-2 h-2 bg-emerald-400 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 빠른 질문 버튼들 -->
            <div class="flex flex-wrap gap-2 mb-3">
              <button 
                v-for="quickQuestion in quickQuestions"
                :key="quickQuestion"
                @click="sendQuickMessage(quickQuestion)"
                :disabled="isLoadingAI"
                class="bg-emerald-100 hover:bg-emerald-200 text-emerald-700 px-3 py-1 rounded-lg text-xs font-medium transition-colors disabled:opacity-50"
              >
                {{ quickQuestion }}
              </button>
            </div>

            <!-- 메시지 입력 영역 -->
            <div class="flex space-x-2">
              <input
                v-model="newMessage"
                @keypress.enter="sendMessage"
                :disabled="isLoadingAI"
                type="text"
                placeholder="메시지를 입력하세요..."
                class="flex-1 bg-white border border-emerald-200 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:border-transparent disabled:opacity-50"
              />
              <button
                @click="sendMessage"
                :disabled="isLoadingAI || !newMessage.trim()"
                class="bg-emerald-500 hover:bg-emerald-600 disabled:bg-gray-300 text-white p-2 rounded-xl transition-colors"
              >
                <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M10.894 2.553a1 1 0 00-1.788 0l-7 14a1 1 0 001.169 1.409l5-1.429A1 1 0 009 15.571V11a1 1 0 112 0v4.571a1 1 0 00.725.962l5 1.428a1 1 0 001.17-1.408l-7-14z"></path>
                </svg>
              </button>
            </div>
          </div>
        </div>

         <!-- 집중도 그래프 -->
         <div class="bg-gradient-to-br from-blue-50 to-blue-100 rounded-3xl shadow-lg p-6 border border-blue-200">
          <div class="mb-6">
            <h3 class="text-xl font-bold text-gray-800">📊 집중도 그래프</h3>
          </div>
          
          <div class="text-center mb-6">
            <div class="w-20 h-20 bg-gradient-to-br from-blue-500 to-blue-600 rounded-full flex items-center justify-center mx-auto mb-4 shadow-lg">
              <span class="text-white text-2xl font-bold">📈</span>
            </div>
            <p class="text-gray-700 text-sm leading-relaxed">
              오늘의 집중도 변화를 확인해보세요
            </p>
          </div>

          <!-- 집중도 미니 그래프 -->
          <div class="bg-white rounded-2xl p-4 border border-blue-200 shadow-sm">
            <div class="flex items-center justify-between mb-3">
              <span class="text-sm font-medium text-gray-700">오늘의 집중도</span>
              <span class="text-sm text-blue-600 font-bold">{{ averageFocus }}%</span>
            </div>
            <svg viewBox="0 0 120 32" class="w-full h-8">
              <polyline
                :points="miniFocusPoints"
                fill="none"
                stroke="#3b82f6"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <circle
                v-for="(y, i) in miniFocusY"
                :key="i"
                :cx="i * 13 + 5"
                :cy="y"
                r="2"
                fill="#3b82f6"
                opacity="0.7"
              />
            </svg>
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

        <!-- IoT Environment Sensors -->
        <div class="bg-white rounded-3xl shadow-lg p-8 border border-gray-100 hover:shadow-xl transition-shadow">
          <h3 class="text-xl font-bold text-gray-800 mb-6">🌡️ 환경 센서 데이터</h3>
          
          <!-- Sensor Grid -->
          <div class="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <!-- Temperature -->
            <div class="text-center p-6 bg-gradient-to-br from-red-50 to-red-100 rounded-2xl border border-red-100 hover:shadow-md transition-shadow">
              <div class="text-4xl mb-3">🌡️</div>
              <div class="text-3xl font-bold text-red-600 mb-2">{{ sensorData.temperature }}°C</div>
              <div class="text-gray-700 font-medium">실내 온도</div>
              <div class="text-xs text-gray-500 mt-1">적정: 20-25°C</div>
            </div>
            
            <!-- Humidity -->
            <div class="text-center p-6 bg-gradient-to-br from-blue-50 to-blue-100 rounded-2xl border border-blue-100 hover:shadow-md transition-shadow">
              <div class="text-4xl mb-3">💧</div>
              <div class="text-3xl font-bold text-blue-600 mb-2">{{ sensorData.humidity }}%</div>
              <div class="text-gray-700 font-medium">습도</div>
              <div class="text-xs text-gray-500 mt-1">적정: 40-60%</div>
            </div>
            
            <!-- Illuminance -->
            <div class="text-center p-6 bg-gradient-to-br from-yellow-50 to-yellow-100 rounded-2xl border border-yellow-100 hover:shadow-md transition-shadow">
              <div class="text-4xl mb-3">💡</div>
              <div class="text-3xl font-bold text-yellow-600 mb-2">{{ sensorData.illuminance }}lx</div>
              <div class="text-gray-700 font-medium">조도</div>
              <div class="text-xs text-gray-500 mt-1">적정: 300-500lx</div>
            </div>
            
            <!-- Noise Level -->
            <div class="text-center p-6 bg-gradient-to-br from-purple-50 to-purple-100 rounded-2xl border border-purple-100 hover:shadow-md transition-shadow">
              <div class="text-4xl mb-3">🔊</div>
              <div class="text-3xl font-bold text-purple-600 mb-2">{{ sensorData.noiseLevel }}dB</div>
              <div class="text-gray-700 font-medium">소음 수준</div>
              <div class="text-xs text-gray-500 mt-1">적정: 30-50dB</div>
            </div>
          </div>
          
          <!-- Sensor Status -->
          <div class="mt-6 p-4 bg-gray-50 rounded-2xl border border-gray-100">
            <div class="flex items-center justify-between">
              <div class="flex items-center space-x-2">
                <div class="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
                <span class="text-sm font-medium text-gray-700">센서 상태: 정상</span>
              </div>
              <div class="text-xs text-gray-500">
                마지막 업데이트: {{ getLastUpdateTime() }}
              </div>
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
import AIChatService from '../services/aiChatService.js'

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

// 챗봇 관련 변수들
const showChatbot = ref(false)
const newMessage = ref('')
const chatMessages = ref([])
const chatMessagesContainer = ref(null)

// 빠른 질문 버튼들
const quickQuestions = ref([
  '집중력 높이는 방법?',
  '공부 계획 세우기',
  '목표 달성 팁',
  '휴식 시간 관리',
  '동기부여 방법',
  '시간 관리 팁'
])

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

// 챗봇 토글 함수
const toggleChatbot = () => {
  showChatbot.value = !showChatbot.value
}

// OpenAI API 호출 함수
const callOpenAI = async (message) => {
  // 사용자 컨텍스트 정보 수집
  const userContext = {
    dailyStudyTime: `${dailyStats.studyTime}시간`,
    dailyTarget: `${dailyStats.targetTime}시간`,
    weeklyStudyTime: `${weeklyStats.studyTime}시간`,
    focus: `${averageFocus.value}%`
  }
  
  // 학습 관련 프롬프트로 향상
  const enhancedMessage = AIChatService.enhancePromptForStudy(message, userContext)
  
  return await AIChatService.sendMessage(enhancedMessage)
}

// 메시지 전송 함수
const sendMessage = async () => {
  if (!newMessage.value.trim() || isLoadingAI.value) return
  
  const userMessage = newMessage.value.trim()
  const messageId = Date.now()
  
  // 사용자 메시지 추가
  chatMessages.value.push({
    id: messageId,
    type: 'user',
    content: userMessage,
    timestamp: new Date()
  })
  
  // 입력창 초기화
  newMessage.value = ''
  
  // 스크롤을 아래로
  scrollToBottom()
  
  // AI 응답 요청
  isLoadingAI.value = true
  
  try {
    const aiResponse = await callOpenAI(userMessage)
    
    // AI 응답 추가
    chatMessages.value.push({
      id: messageId + 1,
      type: 'ai',
      content: aiResponse,
      timestamp: new Date()
    })
    
    // 스크롤을 아래로
    scrollToBottom()
  } finally {
    isLoadingAI.value = false
  }
}

// 빠른 질문 전송 함수
const sendQuickMessage = (question) => {
  newMessage.value = question
  sendMessage()
}

// 시간 포맷팅 함수
const formatTime = (date) => {
  const hours = date.getHours().toString().padStart(2, '0')
  const minutes = date.getMinutes().toString().padStart(2, '0')
  return `${hours}:${minutes}`
}

// 채팅 스크롤을 아래로 이동
const scrollToBottom = () => {
  setTimeout(() => {
    if (chatMessagesContainer.value) {
      chatMessagesContainer.value.scrollTop = chatMessagesContainer.value.scrollHeight
    }
  }, 100)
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

// IoT 센서 데이터 (추후 백엔드에서 가져올 예정)
const sensorData = reactive({
  temperature: 23.5,
  humidity: 45,
  illuminance: 420,
  noiseLevel: 38
})

// 마지막 업데이트 시간 포맷팅
const getLastUpdateTime = () => {
  const now = new Date()
  const hours = now.getHours().toString().padStart(2, '0')
  const minutes = now.getMinutes().toString().padStart(2, '0')
  return `${hours}:${minutes}`
}

// 집중도 그래프 데이터
const miniFocusPoints = ref('')
const miniFocusY = ref([])
const averageFocus = ref(0)

const updateMiniFocusGraph = () => {
  const dates = calendarDates.value.slice(-7) // 최근 7일 데이터만 사용
  miniFocusY.value = dates.map(date => date.focus)
  miniFocusPoints.value = dates.map((_, i) => `${i * 13 + 5},${miniFocusY.value[i]}`).join(' ')
  averageFocus.value = Math.round(miniFocusY.value.reduce((sum, val) => sum + val, 0) / miniFocusY.value.length)
}

// 컴포넌트 마운트 시 집중도 그래프 업데이트
updateMiniFocusGraph()
</script>
