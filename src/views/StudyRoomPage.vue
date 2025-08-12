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
                <div @click="openDateDetail(date)" class="h-full rounded-2xl p-3 hover:shadow-lg transition-all cursor-pointer border-2 flex flex-col justify-between transform hover:scale-105"
                     :class="[
                       date.isToday ? 'bg-gradient-to-br from-blue-100 to-blue-200 border-blue-400 ring-2 ring-blue-300' :
                       date.isFutureDate ? 'bg-gray-50 border-gray-200 opacity-50' :
                       date.hasStudy ? 'bg-gradient-to-br from-orange-50 to-orange-100 border-orange-200 hover:border-orange-300' :
                       'bg-gray-50 border-gray-200 hover:border-gray-300 hover:bg-gray-100',
                       !date.isCurrentMonth ? 'opacity-40' : ''
                     ]">

                  <!-- Date number -->
                  <div class="text-right">
                    <span class="font-bold text-lg" :class="[
                      date.isToday ? 'text-blue-700' :
                      date.isFutureDate ? 'text-gray-400' :
                      date.hasStudy ? 'text-orange-700' : 'text-gray-500'
                    ]">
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

                  <!-- Future date -->
                  <div v-else-if="date.isFutureDate" class="text-xs text-gray-300 text-center font-medium">
                    예정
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

        <!-- Date Detail Popup Modal -->
        <div v-if="showDateDetail" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click.self="closeDateDetail">
          <div class="bg-white rounded-3xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto transform transition-all duration-300 scale-100">
            <!-- Modal Header -->
            <div class="sticky top-0 bg-white rounded-t-3xl border-b border-gray-100 p-6 flex items-center justify-between">
              <div>
                <h3 class="text-2xl font-bold text-gray-900">
                  {{ selectedDate?.date }} 학습 상세
                </h3>
                <p class="text-gray-500 mt-1">
                  {{ selectedDate?.isCurrentMonth ? '현재 달' : '다른 달' }} ·
                  {{ selectedDate?.hasStudy ? '학습 완료' : '휴식일' }}
                </p>
              </div>
              <button @click="closeDateDetail" class="p-2 hover:bg-gray-100 rounded-full transition-colors">
                <svg class="w-6 h-6 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                </svg>
              </button>
            </div>

            <!-- Modal Content -->
            <div class="p-6 space-y-6">
              <!-- 미래 날짜 -->
              <div v-if="selectedDate?.isFutureDate" class="text-center py-8">
                <div class="w-20 h-20 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span class="text-3xl">🔮</span>
                </div>
                <h4 class="text-xl font-semibold text-gray-700 mb-2">미래 날짜</h4>
                <p class="text-gray-500">아직 도래하지 않은 날짜입니다.</p>
              </div>

              <!-- 학습이 없는 날 -->
              <div v-else-if="!selectedDate?.hasStudy" class="text-center py-8">
                <div class="w-20 h-20 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span class="text-3xl">😴</span>
                </div>
                <h4 class="text-xl font-semibold text-gray-700 mb-2">휴식일</h4>
                <p class="text-gray-500">이 날은 학습 기록이 없습니다.</p>
              </div>

              <!-- 학습이 있는 날 -->
              <div v-else class="space-y-6">
                <!-- 기본 통계 -->
                <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
                  <div class="bg-orange-50 rounded-2xl p-4 text-center border border-orange-100">
                    <div class="text-2xl font-bold text-orange-600">{{ selectedDate?.studyTime }}h</div>
                    <div class="text-sm text-orange-500 font-medium">총 학습시간</div>
                  </div>
                  <div class="bg-blue-50 rounded-2xl p-4 text-center border border-blue-100">
                    <div class="text-2xl font-bold text-blue-600">{{ selectedDate?.focus }}%</div>
                    <div class="text-sm text-blue-500 font-medium">평균 집중도</div>
                  </div>
                  <div class="bg-green-50 rounded-2xl p-4 text-center border border-green-100">
                    <div class="text-2xl font-bold text-green-600">{{ selectedDate?.detailedStats?.sessionCount }}</div>
                    <div class="text-sm text-green-500 font-medium">학습 세션</div>
                  </div>
                  <div class="bg-purple-50 rounded-2xl p-4 text-center border border-purple-100">
                    <div class="text-2xl font-bold text-purple-600">{{ selectedDate?.detailedStats?.breakTime }}h</div>
                    <div class="text-sm text-purple-500 font-medium">휴식시간</div>
                  </div>
                </div>

                <!-- 추가 정보 -->
                <div class="grid md:grid-cols-2 gap-6">
                  <div class="bg-gray-50 rounded-2xl p-5">
                    <h5 class="font-semibold text-gray-800 mb-3 flex items-center">
                      <span class="w-2 h-2 bg-orange-400 rounded-full mr-2"></span>
                      학습 세부 정보
                    </h5>
                    <div class="space-y-2 text-sm">
                      <div class="flex justify-between">
                        <span class="text-gray-600">평균 세션 시간</span>
                        <span class="font-medium">{{ selectedDate?.detailedStats?.avgSessionTime }}h</span>
                      </div>
                      <div class="flex justify-between">
                        <span class="text-gray-600">최고 집중 시간</span>
                        <span class="font-medium">{{ selectedDate?.detailedStats?.peakFocusTime }}</span>
                      </div>
                    </div>
                  </div>

                  <!-- 과목별 학습 시간 -->
                  <div class="bg-gray-50 rounded-2xl p-5">
                    <h5 class="font-semibold text-gray-800 mb-3 flex items-center">
                      <span class="w-2 h-2 bg-blue-400 rounded-full mr-2"></span>
                      과목별 학습시간
                    </h5>
                    <div class="space-y-2">
                      <div v-for="subject in selectedDate?.detailedStats?.subjects" :key="subject.name"
                           class="flex items-center justify-between">
                        <div class="flex items-center">
                          <span class="inline-block w-3 h-3 rounded-full mr-2" :class="subject.color.split(' ')[0]"></span>
                          <span class="text-sm font-medium">{{ subject.name }}</span>
                        </div>
                        <span class="text-sm font-bold">{{ subject.time }}h</span>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- 시간대별 집중도 -->
                <div class="bg-gray-50 rounded-2xl p-5">
                  <h5 class="font-semibold text-gray-800 mb-4 flex items-center">
                    <span class="w-2 h-2 bg-green-400 rounded-full mr-2"></span>
                    시간대별 집중도
                  </h5>
                  <div class="grid grid-cols-12 gap-1">
                    <div v-for="hour in Array.from({length: 24}, (_, i) => i)" :key="hour"
                         class="text-center">
                      <div class="h-16 bg-gray-200 rounded-lg mb-1 relative overflow-hidden">
                        <div v-if="selectedDate?.detailedStats?.hourlyFocus?.find(h => h.hour === hour)"
                             class="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-green-400 to-green-300 rounded-lg transition-all duration-500"
                             :style="{ height: `${(selectedDate.detailedStats.hourlyFocus.find(h => h.hour === hour)?.focus || 0)}%` }">
                        </div>
                      </div>
                      <div class="text-xs text-gray-500 font-medium">{{ hour }}</div>
                    </div>
                  </div>
                  <div class="flex justify-between items-center mt-3 text-xs text-gray-500">
                    <span>0시</span>
                    <span>집중도 (%)</span>
                    <span>23시</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- Modal Footer -->
            <div class="sticky bottom-0 bg-white rounded-b-3xl border-t border-gray-100 p-6">
              <button @click="closeDateDetail"
                      class="w-full bg-orange-500 hover:bg-orange-600 text-white font-semibold py-3 px-6 rounded-2xl transition-colors">
                닫기
              </button>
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
                  <div class="w-3 h-3 rounded-full animate-pulse"
                      :class="{
                        'bg-green-500': sensorStatus === 'connected',
                          'bg-yellow-500': sensorStatus === 'disconnected',
                          'bg-red-500': sensorStatus === 'error' || sensorStatus === 'off'
                        }"></div>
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
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import RealtimeService from '../services/realtimeService.js'
import AIChatService from '../services/aiChatService.js'

/** ====== 실시간 센서 ====== **/
const deviceId = ref(localStorage.getItem('deviceId') || 'gochi1001')

const sensorStatus = ref('disconnected') // 'connected'|'disconnected'|'error'|'off'
const lastUpdate = ref<Date|null>(null)

// 화면에 찍을 센서 숫자
const sensorData = reactive({
  temperature: 0,
  humidity: 0,
  illuminance: 0,
  noiseLevel: 0, // (메시지에 없으니 0 유지)
})

// 마지막 업데이트 시간 표시 (WS/HTTP로 받은 lastUpdate 기준)
const getLastUpdateTime = () => {
  if (!lastUpdate.value) return '--:--'
  const d = lastUpdate.value
  return `${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

// WS 브로드캐스트 수신 처리
const handleWSMessage = (msg: any) => {
  if (msg.device_id !== deviceId.value) return

  const s = msg.sensor || {}
  const tmp = Number(s.tmp ?? 0)
  const hum = Number(s.humidity ?? 0)
  const ill = Number(s.illuminance ?? 0)

  sensorData.temperature = Number.isFinite(tmp) ? Number(tmp.toFixed(2)) : 0
  sensorData.humidity    = Number.isFinite(hum) ? Number(hum.toFixed(2)) : 0
  sensorData.illuminance = Number.isFinite(ill) ? Number(ill.toFixed(2)) : 0

  sensorStatus.value = 'connected'
  // 서버에서 내려오는 문자열 타임스탬프가 있으면 그것을 사용
  lastUpdate.value = msg.timestamp_kst ? new Date(msg.timestamp_kst) : new Date()
}

const handleWSStatus = (st: string) => {
  if (st === 'connected'    && sensorStatus.value !== 'off') sensorStatus.value = 'connected'
  if (st === 'disconnected' && sensorStatus.value !== 'off') sensorStatus.value = 'disconnected'
  if (st === 'error') sensorStatus.value = 'error'
}

/** ====== 사용자 정보 ====== **/
const user = reactive({
  nickname: localStorage.getItem('userNickname') || '나방이',
  tier:     localStorage.getItem('userTier') || '알',
  exp:      parseInt(localStorage.getItem('userExp') || '0'),
  maxExp:   1000,
  expPercent: 0
})
user.expPercent = user.maxExp > 0 ? Math.round((user.exp / user.maxExp) * 100) : 0
console.log('🔍 StudyRoomPage user 정보:', user)

/** ====== 챗봇 ====== **/
const isLoadingAI = ref(false)
const aiAdvice = ref('')
const showGoalModal = ref(false)

const showChatbot = ref(false)
const newMessage = ref('')
const chatMessages = ref<any[]>([])
const chatMessagesContainer = ref<HTMLElement|null>(null)

const quickQuestions = ref([
  '집중력 높이는 방법?',
  '공부 계획 세우기',
  '목표 달성 팁',
  '휴식 시간 관리',
  '동기부여 방법',
  '시간 관리 팁'
])

/** ====== 데일리/위클리 통계 ====== **/
const dailyStats = reactive({ studyTime: 4.5, targetTime: 6,  achievement: 75 })
const weeklyStats = reactive({ studyTime: 28,  targetTime: 35, achievement: 80 })

const goalSettings = reactive({ daily: 6, weekly: 35 })

/** ====== 캘린더 ====== **/
const generateCalendarDates = () => {
  const now = new Date()
  const year = now.getFullYear()
  const month = now.getMonth()
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const firstDayOfWeek = new Date(year, month, 1).getDay()
  const dates:any[] = []

  const prevMonth = month === 0 ? 11 : month - 1
  const prevYear = month === 0 ? year - 1 : year
  const daysInPrevMonth = new Date(prevYear, prevMonth + 1, 0).getDate()
  for (let i = firstDayOfWeek - 1; i >= 0; i--) {
    const day = daysInPrevMonth - i
    dates.push({
      date: `${prevYear}-${String(prevMonth + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`,
      day,
      hasStudy: Math.random() > 0.7,
      studyTime: 0,
      focus: 0,
      isCurrentMonth: false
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
      date: `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`,
      day, hasStudy, studyTime, focus,
      isCurrentMonth: true, isToday, isFutureDate
    })
  }

  const totalCells = 42
  const remainingCells = totalCells - dates.length
  const nextMonth = month === 11 ? 0 : month + 1
  const nextYear = month === 11 ? year + 1 : year
  for (let day = 1; day <= remainingCells; day++) {
    dates.push({
      date: `${nextYear}-${String(nextMonth + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`,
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

/** ====== 공부 상태/알림 ====== **/
const isStudying = ref(false)
const showNotification = ref(false)
const notificationMessage = ref('')
const notificationEnter = ref(false)
let notificationTimer: any = null

const showDateDetail = ref(false)
const selectedDate = ref<any|null>(null)

const openDateDetail = (date:any) => {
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

/** ====== 챗봇 ====== **/
const toggleChatbot = () => { showChatbot.value = !showChatbot.value }

const callOpenAI = async (message:string) => {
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
  } finally {
    isLoadingAI.value = false
  }
}

const sendQuickMessage = (q:string) => { newMessage.value = q; sendMessage() }
const formatTime = (d:Date) => `${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
const scrollToBottom = () => {
  setTimeout(()=>{ if (chatMessagesContainer.value) chatMessagesContainer.value.scrollTop = chatMessagesContainer.value.scrollHeight }, 100)
}

/** ====== 목표 저장 ====== **/
const adjustGoal = (type:'daily'|'weekly', amount:number) => {
  if (type === 'daily')  goalSettings.daily  = Math.max(0.5, Math.min(12, goalSettings.daily  + amount))
  if (type === 'weekly') goalSettings.weekly = Math.max(1,   Math.min(70, goalSettings.weekly + amount))
}
const saveGoals = () => {
  dailyStats.targetTime = goalSettings.daily
  weeklyStats.targetTime = goalSettings.weekly
  dailyStats.achievement = Math.round((dailyStats.studyTime / dailyStats.targetTime) * 100)
  weeklyStats.achievement = Math.round((weeklyStats.studyTime / weeklyStats.targetTime) * 100)
  showGoalModal.value = false
}

const getTierEmoji = (tier:string) => ({
  '알':'🥚','애벌레':'🐛','번데기':'🛡️','나방':'🦋','팅커벨':'🧚'
}[tier] || '🥚')

/** ====== 미니 포커스 그래프 ====== **/
const miniFocusPoints = ref('')
const miniFocusY = ref<number[]>([])
const averageFocus = ref(0)
const updateMiniFocusGraph = () => {
  const dates:any[] = calendarDates.value.slice(-7)
  miniFocusY.value = dates.map(d => d.focus)
  miniFocusPoints.value = dates.map((_, i) => `${i * 13 + 5},${miniFocusY.value[i]}`).join(' ')
  const sum = miniFocusY.value.reduce((a,b)=>a+b,0)
  averageFocus.value = Math.round(sum / (miniFocusY.value.length || 1))
}
updateMiniFocusGraph()

/** ====== 마운트 시 최신값 페치 + WS 연결 ====== **/
onMounted(async () => {
  try {
    const latest = await RealtimeService.fetchLatest(deviceId.value)
    const s = latest.sensor || {}
    sensorData.temperature = Number(Number(s.tmp ?? 0).toFixed(2))
    sensorData.humidity    = Number(Number(s.humidity ?? 0).toFixed(2))
    sensorData.illuminance = Number(Number(s.illuminance ?? 0).toFixed(2))
    sensorStatus.value = 'connected'
    lastUpdate.value = latest.timestamp_kst ? new Date(latest.timestamp_kst) : new Date()
  } catch {
    // 데이터가 아직 없을 수 있음 → WS에서 갱신 대기
  }
  RealtimeService.connect(handleWSMessage, handleWSStatus)
})

onUnmounted(() => {
  RealtimeService.disconnect()
})
</script>

