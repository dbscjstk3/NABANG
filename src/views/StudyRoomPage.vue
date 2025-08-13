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
              class="bg-white rounded-2xl p-4 h-[32rem] overflow-y-auto border border-emerald-200 shadow-sm space-y-3"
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
                  <div v-if="message.type === 'ai' " class="flex items-center space-x-2 mb-2">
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
                      <div class="w-2 h-2 bg-emerald-400 rounded-full animate-bounce" style="animation-delay: .1s"></div>
                      <div class="w-2 h-2 bg-emerald-400 rounded-full animate-bounce" style="animation-delay: .2s"></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 빠른 질문 버튼들 -->
            <div class="flex flex-wrap gap-2 mb-3">
              <button
                v-for="q in quickQuestions"
                :key="q"
                @click="sendQuickMessage(q)"
                :disabled="isLoadingAI"
                class="bg-emerald-100 hover:bg-emerald-200 text-emerald-700 px-3 py-1 rounded-lg text-xs font-medium transition-colors disabled:opacity-50"
              >
                {{ q }}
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
      </div>

      <!-- Right Column (ALL sections stay inside this col-span-2) -->
      <div class="lg:col-span-2">
        <!-- Timeline + Weekly Summary -->
        <div class="grid md:grid-cols-1 lg:grid-cols-2 gap-6 mb-8">

          <!-- TODAY: Real-time Study Timeline -->
          <div class="bg-white rounded-3xl shadow-lg p-8 border border-gray-100 hover:shadow-xl transition-shadow">
            <div class="flex items-center justify-between mb-6">
              <div>
                <h3 class="text-xl font-bold text-gray-800 flex items-center">
                  오늘 타임라인
                  <span class="ml-2 inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold"
                        :class="sensorStatus === 'connected' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'">
                    {{ sensorStatus === 'connected' ? 'LIVE' : 'OFFLINE' }}
                  </span>
                </h3>
                <p class="text-gray-500 mt-1 text-sm">{{ todayLabel }}</p>
              </div>

              <div class="flex items-center gap-3">
                <div class="px-3 py-2 rounded-2xl bg-orange-50 border border-orange-100 text-orange-700 text-sm font-semibold">
                  ⏱️ {{ (todayStudyMinutes/60).toFixed(1) }}h
                </div>
                <div class="px-3 py-2 rounded-2xl bg-emerald-50 border border-emerald-100 text-emerald-700 text-sm font-semibold">
                  🎯 {{ isNaN(todayAvgConcentration) ? 0 : Math.round(todayAvgConcentration) }}%
                </div>
              </div>
            </div>

            <!-- time scale -->
            <div class="mb-2 flex justify-between text-[11px] text-gray-400 font-medium">
              <span>00:00</span><span>06:00</span><span>12:00</span><span>18:00</span><span>24:00</span>
            </div>

            <!-- track -->
            <div class="relative h-8 rounded-2xl bg-gray-100 border border-gray-200 overflow-hidden">
              <!-- Study Sessions (blocks only for studied spans) -->
              <div v-for="(s, i) in sessionsToday" :key="i"
                  class="absolute top-0 bottom-0 rounded-2xl shadow-sm"
                  :style="{
                    left: s.leftPct + '%',
                    width: s.widthPct + '%',
                    background: 'linear-gradient(90deg,#34d399,#10b981)'
                  }">
                <!-- optional focus tint by avg -->
                <div class="h-full w-full opacity-20"
                    :style="{ backgroundColor: `rgba(16,185,129,${(s.avgConc || 0)/100})` }"></div>
              </div>

              <!-- now indicator -->
              <div class="absolute top-0 bottom-0 w-[2px] bg-blue-500"
                  :style="{ left: nowPct + '%' }"></div>
            </div>

            <!-- tiny ticks -->
            <div class="mt-2 relative">
              <div class="grid grid-cols-24 gap-0">
                <div v-for="h in 24" :key="h" class="relative">
                  <div class="h-2 border-l border-gray-200"></div>
                </div>
              </div>
            </div>

            <!-- legend -->
            <div class="mt-4 flex items-center gap-4 text-xs text-gray-500">
              <div class="flex items-center gap-2">
                <span class="inline-block w-3 h-3 rounded bg-emerald-400"></span>
                <span>공부 구간</span>
              </div>
              <div class="flex items-center gap-2">
                <span class="inline-block w-[2px] h-3 bg-blue-500"></span>
                <span>현재 시각</span>
              </div>
            </div>
          </div>

          <!-- THIS WEEK: Summary -->
          <div class="bg-white rounded-3xl shadow-lg p-8 border border-gray-100 hover:shadow-xl transition-shadow">
            <div class="flex items-center justify-between mb-6">
              <div>
                <h3 class="text-xl font-bold text-gray-800">이번주 요약</h3>
                <p class="text-gray-500 mt-1 text-sm">{{ weekRangeLabel }}</p>
              </div>
              <div class="flex items-center gap-3">
                <div class="px-3 py-2 rounded-2xl bg-blue-50 border border-blue-100 text-blue-700 text-sm font-semibold">
                  ⏱️ {{ (weekStudyMinutes/60).toFixed(1) }}h
                </div>
                <div class="px-3 py-2 rounded-2xl bg-violet-50 border border-violet-100 text-violet-700 text-sm font-semibold">
                  🎯 {{ isNaN(weekAvgConcentration) ? 0 : Math.round(weekAvgConcentration) }}%
                </div>
              </div>
            </div>

            <!-- tiny bars for each day -->
            <div class="grid grid-cols-7 gap-3">
              <div v-for="d in weekDays" :key="d.date" class="p-3 rounded-2xl bg-gray-50 border border-gray-100">
                <div class="text-xs text-gray-500 mb-2 text-center font-medium">{{ d.label }}</div>
                <div class="h-24 relative">
                  <div class="absolute bottom-0 left-1/2 -translate-x-1/2 w-6 rounded-t-lg bg-gradient-to-t from-blue-400 to-blue-300"
                      :style="{ height: d.barHeight + '%' }"></div>
                </div>
                <div class="mt-2 text-center">
                  <div class="text-[11px] text-gray-500">⏱️ {{ (d.minutes/60).toFixed(1) }}h</div>
                  <div class="text-[11px] text-gray-500">🎯 {{ Math.round(d.avgConc || 0) }}%</div>
                </div>
              </div>
            </div>

            <div class="mt-4 text-[11px] text-gray-400 text-right">* 일일 합계 기준</div>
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
                <div class="w-4 h-4 bg-orange-400 rounded-full shadow-sm"></div>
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
                  @click="openDateDetail(date)"
                  class="h-full rounded-2xl p-3 hover:shadow-lg transition-all cursor-pointer border-2 flex flex-col justify-between transform hover:scale-105"
                  :class="[
                    date.isToday ? 'bg-gradient-to-br from-blue-100 to-blue-200 border-blue-400 ring-2 ring-blue-300' :
                    date.isFutureDate ? 'bg-gray-50 border-gray-200 opacity-50' :
                    date.hasStudy ? 'bg-gradient-to-br from-orange-50 to-orange-100 border-orange-200 hover:border-orange-300' :
                    'bg-gray-50 border-gray-200 hover:border-gray-300 hover:bg-gray-100',
                    !date.isCurrentMonth ? 'opacity-40' : ''
                  ]"
                >
                  <div class="text-right">
                    <span
                      class="font-bold text-lg"
                      :class="[
                        date.isToday ? 'text-blue-700' :
                        date.isFutureDate ? 'text-gray-400' :
                        date.hasStudy ? 'text-orange-700' : 'text-gray-500'
                      ]"
                    >
                      {{ date.day }}
                    </span>
                  </div>

                  <div v-if="date.hasStudy" class="space-y-1">
                    <div class="text-xs text-orange-600 font-bold bg-orange-100 px-2 py-1 rounded-full text-center">
                      {{ date.studyTime }}h
                    </div>
                    <div class="text-xs text-blue-600 font-bold bg-blue-100 px-2 py-1 rounded-full text-center">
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

        <!-- IoT Environment Sensors -->
        <div class="bg-white rounded-3xl shadow-lg p-8 border border-gray-100 hover:shadow-xl transition-shadow">
          <h3 class="text-xl font-bold text-gray-800 mb-6">🌡️ 환경 센서 데이터</h3>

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
                <div
                  class="w-3 h-3 rounded-full animate-pulse"
                  :class="{
                    'bg-green-500': sensorStatus === 'connected',
                    'bg-yellow-500': sensorStatus === 'disconnected',
                    'bg-red-500': sensorStatus === 'error' || sensorStatus === 'off'
                  }"
                ></div>
                <span class="text-sm font-medium text-gray-700">
                  센서 상태:
                  <span v-if="sensorStatus==='connected'">정상</span>
                  <span v-else-if="sensorStatus==='off'">종료</span>
                  <span v-else-if="sensorStatus==='disconnected'">연결 대기</span>
                  <span v-else>오류</span>
                </span>
              </div>
              <div class="text-xs text-gray-500">
                마지막 업데이트: {{ getLastUpdateTime() }}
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
import { ref, reactive, onMounted, onUnmounted, computed } from 'vue'
import AIChatService from '../services/aiChatService.js'
import RealtimeService from '../services/realtimeService.js'

// == (NEW) 디바이스 아이디 가져오기 ==
const deviceId = ref(localStorage.getItem('deviceId') || 'gochi7777')

// 사용자 정보
const user = reactive({
  nickname: localStorage.getItem('userNickname') || '나방이',
  tier: localStorage.getItem('userTier') || '알',
  exp: parseInt(localStorage.getItem('userExp')) || 0,
  maxExp: parseInt(localStorage.getItem('userMaxExp')) || 1000,
  expPercent: 0
})
user.expPercent = user.maxExp > 0 ? Math.round((user.exp / user.maxExp) * 100) : 0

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
  '시간 관리 팁'
])

const dailyStats = reactive({ studyTime: 4.5, targetTime: 6, achievement: 75 })
const weeklyStats = reactive({ studyTime: 28, targetTime: 35, achievement: 80 })
const goalSettings = reactive({ daily: 6, weekly: 35 })

// === 캘린더 ===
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
  for (let i = firstDayOfWeek - 1; i >= 0; i--) {
    const day = daysInPrevMonth - i
    dates.push({
      date: `${prevYear}-${String(prevMonth + 1).padStart(2,'0')}-${String(day).padStart(2,'0')}`,
      day, hasStudy: Math.random() > 0.7, studyTime: 0, focus: 0, isCurrentMonth: false
    })
  }
  const today = now.getDate()
  for (let day = 1; day <= daysInMonth; day++) {
    const isFutureDate = day > today
    const isToday = day === today
    let hasStudy, studyTime, focus
    if (isFutureDate) {
      hasStudy = false; studyTime = 0; focus = 0
    } else if (isToday) {
      hasStudy = true
      studyTime = dailyStats.studyTime.toString()
      focus = Math.floor(dailyStats.achievement * 0.8 + 20)
    } else {
      hasStudy = Math.random() > 0.3
      studyTime = hasStudy ? (Math.random() * 6 + 1).toFixed(1) : 0
      focus = hasStudy ? Math.floor(Math.random() * 40) + 60 : 0
    }
    dates.push({
      date: `${year}-${String(month + 1).padStart(2,'0')}-${String(day).padStart(2,'0')}`,
      day, hasStudy, studyTime, focus,
      isCurrentMonth: true, isToday, isFutureDate
    })
  }
  const totalCells = 42
  const remaining = totalCells - dates.length
  const nextMonth = month === 11 ? 0 : month + 1
  const nextYear = month === 11 ? year + 1 : year
  for (let day = 1; day <= remaining; day++) {
    dates.push({
      date: `${nextYear}-${String(nextMonth + 1).padStart(2,'0')}-${String(day).padStart(2,'0')}`,
      day, hasStudy: false, studyTime: 0, focus: 0, isCurrentMonth: false, isFutureDate: true
    })
  }
  return dates
}
const calendarDates = ref(generateCalendarDates())
const getCurrentMonthYear = () => {
  const now = new Date()
  return now.toLocaleDateString('ko-KR', { year: 'numeric', month: 'long' })
}

// 공부 상태 알림
const isStudying = ref(false)
const showNotification = ref(false)
const notificationMessage = ref('')
const notificationEnter = ref(false)
let notificationTimer = null

// 날짜 상세
const showDateDetail = ref(false)
const selectedDate = ref(null)
const openDateDetail = (date) => {
  if (date.isFutureDate || !date.hasStudy) {
    selectedDate.value = { ...date }
  } else {
    selectedDate.value = {
      ...date,
      detailedStats: {
        totalStudyTime: date.studyTime,
        breakTime: (Math.random() * 2).toFixed(1),
        sessionCount: Math.floor(Math.random() * 4) + 1,
        avgSessionTime: (parseFloat(date.studyTime) / (Math.floor(Math.random() * 4) + 1)).toFixed(1),
        peakFocusTime: `${Math.floor(Math.random() * 12) + 9}:${Math.floor(Math.random() * 60).toString().padStart(2,'0')}`,
        subjects: [
          { name: '수학', time: (Math.random()*2+1).toFixed(1), color: 'bg-blue-100 text-blue-700' },
          { name: '영어', time: (Math.random()*2+1).toFixed(1), color: 'bg-green-100 text-green-700' },
          { name: '국어', time: (Math.random()*1.5+0.5).toFixed(1), color: 'bg-purple-100 text-purple-700' }
        ].slice(0, Math.floor(Math.random()*3)+1),
        hourlyFocus: Array.from({length:24},(_,i)=>({hour:i, focus: Math.random() > 0.7 ? Math.floor(Math.random()*40)+60 : 0})).filter(h=>h.focus>0)
      }
    }
  }
  showDateDetail.value = true
}
const closeDateDetail = () => { showDateDetail.value = false; selectedDate.value = null }

// 공부하기 버튼 (지금은 UI만; 추후 MQTT publish API로 연결 예정)
const toggleStudy = () => {
  isStudying.value = !isStudying.value
  notificationMessage.value = isStudying.value ? '공부를 시작합니다!' : '공부를 종료했습니다!'
  showNotification.value = true
  setTimeout(() => {
    notificationEnter.value = true
    clearTimeout(notificationTimer)
    notificationTimer = setTimeout(() => {
      notificationEnter.value = false
      setTimeout(() => { showNotification.value = false }, 500)
    }, 5000)
  }, 10)
}

const getCurrentTime = () => {
  const now = new Date()
  return `${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}`
}

// 챗봇
const toggleChatbot = () => { showChatbot.value = !showChatbot.value }
const callOpenAI = async (message) => {
  const userContext = {
    dailyStudyTime: `${dailyStats.studyTime}시간`,
    dailyTarget: `${dailyStats.targetTime}시간`,
    weeklyStudyTime: `${weeklyStats.studyTime}시간`,
    focus: `${averageFocus.value}%`
  }
  const enhanced = AIChatService.enhancePromptForStudy(message, userContext)
  return await AIChatService.sendMessage(enhanced)
}
const sendMessage = async () => {
  if (!newMessage.value.trim() || isLoadingAI.value) return
  const userMessage = newMessage.value.trim()
  const id = Date.now()
  chatMessages.value.push({ id, type: 'user', content: userMessage, timestamp: new Date() })
  newMessage.value = ''
  scrollToBottom()
  isLoadingAI.value = true
  try {
    const aiResponse = await callOpenAI(userMessage)
    chatMessages.value.push({ id: id+1, type: 'ai', content: aiResponse, timestamp: new Date() })
    scrollToBottom()
  } finally { isLoadingAI.value = false }
}
const sendQuickMessage = (q) => { newMessage.value = q; sendMessage() }
const formatTime = (d) => `${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
const scrollToBottom = () => {
  setTimeout(()=>{ if (chatMessagesContainer.value) chatMessagesContainer.value.scrollTop = chatMessagesContainer.value.scrollHeight }, 100)
}

// 목표 저장
const adjustGoal = (type, amount) => {
  if (type === 'daily') goalSettings.daily = Math.max(0.5, Math.min(12, goalSettings.daily + amount))
  if (type === 'weekly') goalSettings.weekly = Math.max(1, Math.min(70, goalSettings.weekly + amount))
}
const saveGoals = () => {
  dailyStats.targetTime = goalSettings.daily
  weeklyStats.targetTime = goalSettings.weekly
  dailyStats.achievement = Math.round((dailyStats.studyTime / dailyStats.targetTime) * 100)
  weeklyStats.achievement = Math.round((weeklyStats.studyTime / weeklyStats.targetTime) * 100)
  showGoalModal.value = false
}

const getTierEmoji = (tier) => ({
  '알':'🥚','애벌레':'🐛','번데기':'🛡️','나방':'🦋','팅커벨':'🧚'
}[tier] || '🥚')

// === (핵심) 실시간 센서 데이터 ===
const sensorData = reactive({
  temperature: 0, humidity: 0, illuminance: 0, noiseLevel: 0
})
const sensorStatus = ref('disconnected')
const lastUpdate = ref(null)

// 표시에 쓰는 포맷터들
const getLastUpdateTime = () => {
  if (!lastUpdate.value) return '--:--'
  const d = lastUpdate.value
  return `${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

const handleStatus = (st) => {
  // 'connected' | 'error' | 'disconnected'
  if (st === 'connected' && sensorStatus.value !== 'off') sensorStatus.value = 'connected'
  if (st === 'error') sensorStatus.value = 'error'
  if (st === 'disconnected' && sensorStatus.value !== 'off') sensorStatus.value = 'disconnected'
}

// === 미니 포커스 그래프 ===
const miniFocusPoints = ref('')
const miniFocusY = ref([])
const averageFocus = ref(0)
const updateMiniFocusGraph = () => {
  const dates = calendarDates.value.slice(-7)
  miniFocusY.value = dates.map(d => d.focus)
  miniFocusPoints.value = dates.map((_, i) => `${i*13+5},${miniFocusY.value[i]}`).join(' ')
  const sum = miniFocusY.value.reduce((a,b)=>a+b,0)
  averageFocus.value = Math.round(sum / (miniFocusY.value.length || 1))
}
updateMiniFocusGraph()

// === 새 상태: 오늘 타임라인 & 주간 요약 ===
const todayLabel = new Date().toLocaleDateString('ko-KR', { month: 'long', day: 'numeric', weekday: 'short' })
const samplesToday = ref([]) // {ts: Date, conc: number, pure: number}
const sessionsToday = ref([]) // {startMin,endMin,avgConc,leftPct,widthPct}
const todayStudyMinutes = ref(0)
const todayAvgConcentration = ref(0)

const nowPct = computed(() => {
  const now = new Date()
  const m = now.getHours()*60 + now.getMinutes() + now.getSeconds()/60
  return (m/1440)*100
})

// 스터디 여부 판단 기준: (A) pure_study_time 증가 또는 (B) concentration >= threshold
const CONC_THRESHOLD = 50 // % 기준, 필요시 조정
let lastPure = null

function addSample(ts, conc, pure) {
  const d = new Date(ts)
  // 오늘 날짜만 유지
  const KST = new Date()
  const isSameDay = (a,b) => a.getFullYear()===b.getFullYear() && a.getMonth()===b.getMonth() && a.getDate()===b.getDate()
  if (!isSameDay(d, KST)) return

  samplesToday.value.push({ ts: d, conc: Number(conc) || 0, pure: (pure==null? null : Number(pure)) })
  // 메모리 보호: 하루치만 남기기 (자정 넘으면 초기화는 서버/라우터 전환에도 처리)
  samplesToday.value = samplesToday.value.slice(-20000)

  rebuildSessions()
}

function minuteOfDay(dateObj) {
  return dateObj.getHours()*60 + dateObj.getMinutes() + dateObj.getSeconds()/60
}

function rebuildSessions() {
  // 5초 샘플 간격 가정. 공부 샘플만 추려서 인접(<=10초)하면 같은 세션으로 병합
  const studyFlags = []
  for (let i=0; i<samplesToday.value.length; i++) {
    const s = samplesToday.value[i]
    let inc = false
    if (lastPure == null && s.pure != null) lastPure = s.pure
    if (s.pure != null && lastPure != null && s.pure > lastPure) inc = true
    lastPure = (s.pure != null ? s.pure : lastPure)
    const concOk = s.conc >= CONC_THRESHOLD
    studyFlags.push(inc || concOk)
  }

  // 세션 빌드
  const segs = []
  let cur = null
  let curConcs = []

  for (let i=0; i<samplesToday.value.length; i++) {
    const s = samplesToday.value[i]
    const isStudy = studyFlags[i]
    if (isStudy) {
      if (!cur) {
        cur = { start: s.ts }
        curConcs = []
      }
      cur.last = s.ts
      curConcs.push(s.conc || 0)
    } else {
      if (cur) {
        segs.push({ start: cur.start, end: cur.last, avgConc: avg(curConcs) })
        cur = null
        curConcs = []
      }
    }
  }
  if (cur) segs.push({ start: cur.start, end: cur.last, avgConc: avg(curConcs) })

  // 10초(=0.166분) 이하 간격은 이어붙이기 (세션 붙이기)
  const merged = []
  const MAX_GAP_MIN = 10/60
  for (const s of segs) {
    if (!merged.length) { merged.push(s); continue; }
    const last = merged[merged.length-1]
    const gapMin = (s.start - last.end)/60000
    if (gapMin <= MAX_GAP_MIN) {
      // merge
      last.end = s.end
      last.avgConc = (last.avgConc + s.avgConc)/2
    } else {
      merged.push(s)
    }
  }

  // 분/퍼센트 환산 + 총합/평균 업데이트
  let totalMin = 0
  let allConc = []
  sessionsToday.value = merged.map(m => {
    const startMin = minuteOfDay(m.start)
    const endMin = Math.max(startMin, minuteOfDay(m.end))
    totalMin += (endMin - startMin)
    allConc.push(m.avgConc || 0)
    const leftPct = (startMin/1440)*100
    const widthPct = ((endMin - startMin)/1440)*100
    return { startMin, endMin, avgConc: m.avgConc, leftPct, widthPct }
  })
  todayStudyMinutes.value = Math.round(totalMin)
  todayAvgConcentration.value = avg(allConc)
}

function avg(arr){ if(!arr.length) return 0; return arr.reduce((a,b)=>a+b,0)/arr.length }

// === 주간 요약 (daily_summary 사용) ===
const weekDays = ref([]) // [{date,label, minutes, avgConc, barHeight}]
const weekStudyMinutes = ref(0)
const weekAvgConcentration = ref(0)
const weekRangeLabel = computed(() => {
  const now = new Date()
  const day = now.getDay() // 0=일
  const start = new Date(now); start.setDate(now.getDate() - day)
  const end = new Date(now);   end.setDate(start.getDate() + 6)
  const fmt = (d)=> d.toLocaleDateString('ko-KR',{month:'numeric', day:'numeric'})
  return `${fmt(start)} - ${fmt(end)}`
})

async function fetchWeeklySummary(){
  // TODO: 실제 API 바꿔 달기
  // 예: GET /api/daily_summary?device_id=...&from=YYYY-MM-DD&to=YYYY-MM-DD
  // 여기서는 목업/placeholder
  const now = new Date()
  const day = now.getDay()
  const start = new Date(now); start.setDate(now.getDate() - day)
  const tmp = []
  for (let i=0;i<7;i++){
    const d = new Date(start); d.setDate(start.getDate()+i)
    // placeholder 값 (실서버에선 응답 사용)
    tmp.push({
      date: d.toISOString().slice(0,10),
      label: ['일','월','화','수','목','금','토'][i],
      minutes: 30 + i*10,     // sum_pure_study_time (분)
      avgConc: 50 + i*3       // avg_concentration (%)
    })
  }
  applyWeek(tmp)
}

function applyWeek(rows){
  weekDays.value = rows.map(r => ({
    ...r,
    barHeight: Math.min(100, Math.round((r.minutes/ (60*4)) * 100)) // 4h=100% 스케일 (원하면 조정)
  }))
  weekStudyMinutes.value = rows.reduce((a,b)=>a+(b.minutes||0),0)
  // 주간 평균 집중도: 일평균의 평균
  const concs = rows.map(r=>r.avgConc||0)
  weekAvgConcentration.value = avg(concs)
}

// === WS 수신: UI 업데이트 + 타임라인 적재 (단일 함수) ===
// === WS 수신: UI 업데이트 + 타임라인 적재 (단일 함수) ===
const handleSensorMessage = (rawMsg) => {
  // 1) 문자열이면 JSON 파싱
  let msg = rawMsg
  if (typeof rawMsg === 'string') {
    try { msg = JSON.parse(rawMsg) } catch (e) {
      console.warn('[WS] JSON parse 실패:', rawMsg)
      return
    }
  }

  // 2) 래핑/비래핑 모두 지원
  //    - wrapped: { type:'sensor', data:{...} }
  //    - flat   : { device_id, concentration, ... }
  const d = (msg && msg.type === 'sensor' && msg.data) ? msg.data : msg
  if (!d || typeof d !== 'object') return

  // 3) sensor: 객체 or 문자열 JSON
  let sensorObj = d.sensor
  if (sensorObj && typeof sensorObj === 'string') {
    try { sensorObj = JSON.parse(sensorObj) } catch { sensorObj = {} }
  }
  sensorObj = sensorObj || {}

  // 4) 패널 UI 업데이트 (숫자 보정)
  const toNum2 = (v) => Number.isFinite(+v) ? Number(Number(v).toFixed(2)) : 0
  sensorData.temperature  = toNum2(sensorObj.tmp)
  sensorData.humidity     = toNum2(sensorObj.humidity)
  sensorData.illuminance  = toNum2(sensorObj.illuminance)
  lastUpdate.value = new Date()

  // 5) 타임스탬프: timestamp_kst(ISO) 우선
  let ts = new Date()
  if (d.timestamp_kst) {
    ts = new Date(d.timestamp_kst)
  } else if (d.timestamp) {
    // seconds or millis 모두 커버
    const n = Number(d.timestamp)
    ts = new Date(n > 1e12 ? n : n * 1000)
  }

  // 6) concentration: 0~10 → ×10 (퍼센트화)
  const rawC = Number(d.concentration ?? 0)
  const concPct = Number.isFinite(rawC) ? (rawC <= 10 ? rawC * 10 : rawC) : 0

  // 7) 순공시간(분)
  const pure = d.pure_study_time != null ? Number(d.pure_study_time) : null

  // 8) 타임라인 샘플 추가
  addSample(ts, concPct, pure)

  // (선택) 새 샘플 들어왔으니 API로 세션 recompute(서버 버전 쓰는 경우)
  onLiveSampleArrived()

  // 상태 로깅
  console.log('[WS] 수신', { ts, concPct, pure, sensorObj })
}

async function fetchSessionsFromAPI(hours = 12) {
  const data = await RealtimeService.getSessionsWindow(deviceId.value, hours)
  // data.sessions: [{ start, end, minutes, avg_concentration(0~10) }, ...]
  let totalMin = 0
  const concList = []

  sessionsToday.value = (data.sessions || []).map(s => {
    // KST iso를 Date로
    const start = new Date(s.start)
    const end   = new Date(s.end)

    const startMin = start.getHours()*60 + start.getMinutes()
    const endMin   = end.getHours()*60 + end.getMinutes() // 분 단위로 충분
    const leftPct  = (startMin / 1440) * 100
    const widthPct = ((endMin - startMin) / 1440) * 100

    totalMin += s.minutes || 0

    // 평균 집중도: 0~10 → 프론트에서 ×10
    const avg100 = typeof s.avg_concentration === 'number'
      ? (s.avg_concentration * 10)
      : 0
    // 분 수 가중 평균용으로 minutes 만큼 축적(간단히 minutes번 push 대신 가중 평균 계산)
    if (s.avg_concentration != null && s.minutes) {
      concList.push({ val: avg100, w: s.minutes })
    }

    return {
      startMin, endMin, leftPct, widthPct,
      avgConc: avg100 // 0~100 변환된 값으로 저장하면 UI에서 그대로 %
    }
  })

  todayStudyMinutes.value = totalMin

  // 가중 평균(분 가중)
  const sumW = concList.reduce((a, b) => a + b.w, 0)
  const sumVW = concList.reduce((a, b) => a + (b.val * b.w), 0)
  todayAvgConcentration.value = sumW ? (sumVW / sumW) : 0
}

// WS로 새 샘플 들어오면 재요청(디바운스)
let refetchTimer = null
function onLiveSampleArrived() {
  clearTimeout(refetchTimer)
  refetchTimer = setTimeout(() => fetchSessionsFromAPI(12), 1500)
}

// 마운트 시 주간 요약 불러오기
onMounted(() => {
  fetchWeeklySummary()
  fetchSessionsFromAPI(12)
  RealtimeService.connectSensor(deviceId.value, handleSensorMessage, handleStatus)
})


onUnmounted(() => {
  RealtimeService.disconnectSensor(deviceId.value)
})

// 오늘 1분마다 now indicator 반영용(선택)
setInterval(()=>{}, 60000)

</script>
