<template>
  <div class="fixed inset-0 bg-gray-900 flex flex-col" style="z-index: 100;">
    <!-- Header - 고정 높이 -->
    <div class="h-14 bg-gray-800 shadow-md px-6 flex justify-between items-center border-b border-gray-700"
      style="z-index: 1000; position: relative;">
      <!-- 좌측: 스터디룸 정보 -->
      <div class="text-white flex-1 min-w-0">
        <h1 class="text-lg font-bold truncate">{{ studyInfo.title || '스터디룸' }}</h1>
        <p class="text-sm opacity-80 truncate">
          호스트: {{ studyInfo.hostNickname || '호스트' }} |
          참여인원: {{ studyInfo.currentParticipants || 1 }}/{{ studyInfo.maxParticipants || 4 }}
        </p>
      </div>

      <!-- 우측: 버튼들 -->
      <div class="flex space-x-3 flex-shrink-0">
        <button v-if="isHost" @click="finishStudyRoom" :disabled="isFinishing"
          class="bg-orange-500 hover:bg-orange-600 text-white px-4 py-2 rounded-xl text-base">
          {{ isFinishing ? '종료 중...' : '종료하기' }}
        </button>
        <button @click="leaveStudyRoom" :disabled="isLeaving"
          class="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-xl text-base">
          {{ isLeaving ? '나가는 중...' : '나가기' }}
        </button>
        <!-- 채팅 토글 버튼 - 강제로 보이게 -->
        <button @click="toggleChat"
          class="bg-blue-500 hover:bg-blue-700 text-white px-4 py-2 rounded-xl text-base"
          style="min-width: 100px; z-index: 9999; position: relative;">
          <span>{{ isChatVisible ? '채팅닫기' : '채팅열기' }}</span>
          <span v-if="!isChatVisible && unreadMessageCount > 0"
            class="absolute -top-2 -right-2 bg-red-500 text-white text-sm rounded-full w-6 h-6 flex items-center justify-center">
            {{ unreadMessageCount > 9 ? '9+' : unreadMessageCount }}
          </span>
        </button>
      </div>
    </div>

    <!-- Main Content Area - 나머지 전체 높이 -->
    <div class="flex-1 flex" style="height: calc(100vh - 4.5rem);">
      <!-- Main Focus Area -->
      <div class="flex-1 p-2" style="height: 100%; overflow: hidden;">
        <!-- Focus Cards Container -->
        <div class="flex flex-col" style="height: 100%;">
          <!-- Other Participants Focus Cards -->
          <div class="flex-1" style="height: calc(100% - 140px); overflow: hidden;">
            <h4 class="text-sm font-bold text-white mb-2" style="height: 24px;">다른 참여자들</h4>
            <div class="flex space-x-3 overflow-x-auto" style="height: calc(100% - 30px); max-height: 120px;">
              <div v-for="participant in participants" :key="participant.id"
                class="bg-gray-800 rounded-lg shadow-lg p-3 flex flex-col items-center justify-center border border-gray-700 min-w-[150px] flex-shrink-0"
                style="height: 120px;">
                <div class="w-12 h-12 bg-purple-500 rounded-full flex items-center justify-center mb-2">
                  <span class="text-lg">{{ participant.emoji }}</span>
                </div>
                <h3 class="text-base font-bold text-white mb-2 text-center w-full px-1" 
                    style="height: 24px; line-height: 1.2; word-break: break-word; overflow-wrap: break-word;">
                  {{ participant.name }}
                </h3>

                <!-- Focus Score -->
                <div class="text-center mb-2" style="height: 32px;">
                  <div class="text-sm font-bold text-purple-400">{{ participant.focusScore || 0 }}점</div>
                  <div class="text-xs text-gray-400">집중도</div>
                </div>

                <!-- Progress Bar -->
                <div class="w-full bg-gray-700 rounded-full" style="height: 6px;">
                  <div class="bg-purple-500 h-full rounded-full transition-all duration-500"
                    :style="{ width: `${participant.focusScore || 0}%` }"></div>
                </div>
              </div>

              <!-- Empty State -->
              <div v-if="participants.length === 0"
                class="bg-gray-800 rounded-lg shadow-lg p-3 flex flex-col items-center justify-center border border-gray-700 min-w-[150px] flex-shrink-0">
                <div class="w-12 h-12 bg-gray-600 rounded-full flex items-center justify-center mb-2">
                  <span class="text-lg text-gray-400">👥</span>
                </div>
                <h3 class="text-sm font-bold text-gray-400 mb-2 text-center">대기 중</h3>
                <p class="text-sm text-gray-500 text-center">다른 참여자가 들어올 예정입니다!</p>
              </div>
            </div>
          </div>

          <!-- Current User Focus Card - 고정 높이 -->
          <div class="bg-gray-800 rounded-lg shadow-lg p-4 flex items-start border border-gray-700 mt-2"
            style="height: 480px;">
            <div class="w-12 h-12 bg-orange-500 rounded-full flex items-center justify-center mr-3">
              <span class="text-lg">🦋</span>
            </div>
            <div class="flex-1">
              <h3 class="text-lg font-bold text-white mb-3">{{ currentUser.nickname }} (나)</h3>

              <!-- Focus Score -->
              <div class="flex items-center space-x-3 mb-4">
                <div class="text-center">
                  <div class="text-sm font-bold text-orange-400">{{ myFocusScore }}점</div>
                  <div class="text-sm text-gray-400">집중도</div>
                </div>

                <!-- Progress Bar -->
                <div class="flex-1 bg-gray-700 rounded-full h-2">
                  <div class="bg-orange-500 h-2 rounded-full transition-all duration-500"
                    :style="{ width: `${myFocusScore}%` }"></div>
                </div>
              </div>

              <!-- Study Session Info -->
              <div class="grid grid-cols-2 gap-3 mb-4">
                <div class="bg-gray-700 rounded-lg p-3 text-center">
                  <div class="text-lg font-bold text-blue-400">{{ studyDuration }}</div>
                  <div class="text-xs text-gray-400">학습시간</div>
                </div>
                <div class="bg-gray-700 rounded-lg p-3 text-center">
                  <div class="text-lg font-bold text-green-400">{{ todayGoalProgress }}%</div>
                  <div class="text-xs text-gray-400">오늘 목표</div>
                </div>
              </div>

              <!-- Focus History Chart -->
              <div class="mb-4">
                <div class="flex justify-between items-center mb-2">
                  <h4 class="text-sm font-semibold text-white">집중도 변화 (최근 12시간)</h4>
                  <span class="text-xs text-gray-400">{{ getChartTimeRange() }}</span>
                </div>
                
                <!-- Chart Container -->
                <div class="bg-gray-700 rounded-lg p-3">
                  <!-- Y-axis labels -->
                  <div class="flex justify-between text-xs text-gray-400 mb-1">
                    <span>0%</span>
                    <span>50%</span>
                    <span>100%</span>
                  </div>
                  
                  <!-- Chart bars with values -->
                  <div class="flex items-end justify-between h-16 mb-2 relative">
                    <div v-for="(score, index) in focusHistory" :key="index" 
                      class="flex flex-col items-center group cursor-pointer"
                      :style="{ width: 'calc(100% / 12 - 2px)' }">
                      
                      <!-- Value label on hover -->
                      <div class="opacity-0 group-hover:opacity-100 transition-opacity duration-200 
                                  absolute -top-6 bg-gray-900 text-white text-xs px-2 py-1 rounded 
                                  pointer-events-none z-10"
                           :style="{ transform: 'translateX(-50%)' }">
                        {{ score }}%
                      </div>
                      
                      <!-- Bar -->
                      <div class="w-full rounded-t-sm transition-all duration-500 relative"
                           :class="getBarColor(score)"
                           :style="{ height: `${Math.max(score * 0.6, 3)}px` }">
                        
                        <!-- Value on top of bar for high values -->
                        <div v-if="score >= 85" 
                             class="absolute -top-5 left-1/2 transform -translate-x-1/2 
                                    text-xs font-bold text-white">
                          {{ score }}
                        </div>
                      </div>
                      
                      <!-- Time labels for every 3rd bar -->
                      <div v-if="index % 3 === 0" 
                           class="text-xs text-gray-500 mt-1 transform rotate-45 origin-left">
                        {{ getTimeLabel(index) }}
                      </div>
                    </div>
                  </div>
                  
                  <!-- Chart statistics -->
                  <div class="flex justify-between items-center pt-2 border-t border-gray-600">
                    <div class="text-xs text-gray-400">
                      평균: <span class="text-orange-400 font-semibold">{{ getAverageFocus() }}%</span>
                    </div>
                    <div class="text-xs text-gray-400">
                      최고: <span class="text-green-400 font-semibold">{{ getMaxFocus() }}%</span>
                    </div>
                    <div class="text-xs text-gray-400">
                      트렌드: <span :class="getTrendColor()" class="font-semibold">{{ getTrendDirection() }}</span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Motivational Message -->
              <div class="bg-gradient-to-r from-purple-600 to-blue-600 rounded-lg p-3 text-center">
                <div class="text-sm font-medium text-white">{{ motivationalMessage }}</div>
                <div class="text-xs text-purple-200 mt-1">{{ getTimeBasedMessage() }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Chat Area (토글 가능) -->
      <div v-if="isChatVisible" class="w-80 bg-white rounded-xl border-l border-gray-200 flex flex-col"
        style="height: 100%; overflow: hidden; flex-shrink: 0;">
        <!-- Chat Header -->
        <div class="p-3 border-b border-gray-200 flex justify-between items-center" style="height: 55px;">
          <div>
            <h3 class="font-bold text-gray-800 text-base">💬 채팅</h3>
            <div class="text-sm mt-1" :class="isConnected ? 'text-green-600' : 'text-red-600'">
              {{ isConnected ? '🟢 연결됨' : '🔴 연결 중...' }}
            </div>
          </div>
          <!-- 채팅창 닫기 버튼 -->
          <button @click="toggleChat" class="text-gray-500 hover:text-gray-700 p-2 rounded-lg hover:bg-gray-100">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
            </svg>
          </button>
        </div>

        <!-- Chat Messages -->
        <div ref="chatContainer" class="overflow-y-auto p-3 space-y-2" style="height: calc(100% - 100px);">
          <div v-for="message in chatMessages" :key="message.id" class="space-y-2">
            <!-- 내가 보낸 메시지 -->
            <div v-if="message.senderNickname === currentUser.nickname" class="flex justify-end">
              <div class="max-w-xs">
                <div class="flex items-center justify-end mb-1">
                  <span class="text-sm text-gray-500">{{ formatTimestamp(message.timestamp) }}</span>
                </div>
                <div class="bg-blue-500 text-white rounded-lg px-4 py-3 break-words">
                  <p class="text-base">{{ message.message }}</p>
                </div>
              </div>
            </div>
            
            <!-- 다른 사람이 보낸 메시지 -->
            <div v-else class="flex justify-start">
              <div class="max-w-xs">
                <div class="flex items-center mb-1">
                  <span class="font-bold text-base text-gray-800 bg-gray-200 px-2 py-1 rounded-full text-sm">{{ message.senderNickname }}</span>
                  <span class="text-sm text-gray-500 ml-2">{{ formatTimestamp(message.timestamp) }}</span>
                </div>
                <div class="bg-gray-100 text-gray-700 rounded-lg px-4 py-3 break-words">
                  <p class="text-base">{{ message.message }}</p>
                </div>
              </div>
            </div>
          </div>

          <!-- 메시지가 없을 때 -->
          <div v-if="chatMessages.length === 0" class="text-center text-gray-400 py-8">
            <p class="text-base">아직 메시지가 없습니다.</p>
            <p class="text-sm mt-2">첫 메시지를 보내보세요! 👋</p>
          </div>
        </div>

        <!-- Chat Input -->
        <div class="p-1 border-t border-gray-200" style="height: 50px;">
          <form @submit.prevent="sendMessage" class="flex space-x-2">
            <input v-model="newMessage" type="text" placeholder="메시지를 입력하세요..."
              class="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent text-sm"
              maxlength="500" :disabled="!isConnected">
            <button type="submit" :disabled="!newMessage.trim() || !isConnected"
              class="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm">
              전송
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Client } from '@stomp/stompjs'
import SockJS from 'sockjs-client'
import api from '../services/api.js'

const route = useRoute()
const router = useRouter()

const props = defineProps({
  user: Object
})

// 사용자 정보 가져오기 - localStorage 또는 props 사용
const getUserInfo = () => {
  // props로 전달받은 user 정보가 있으면 우선 사용
  if (props.user && props.user.nickname) {
    return {
      id: props.user.userId || localStorage.getItem('userId') || 1,
      nickname: props.user.nickname
    }
  }

  // localStorage에서 사용자 정보 가져오기
  const nickname = localStorage.getItem('userNickname')
  const userId = localStorage.getItem('userId')

  if (nickname && userId) {
    return {
      id: userId, // parseInt 제거하여 원본 타입 유지
      nickname: nickname
    }
  }

  // 기본값
  return { id: 1, nickname: '게스트' }
}

// 스터디 정보 상태
const studyInfo = ref({
  id: null,
  title: '',
  maxParticipants: 0,
  currentParticipants: 0,
  hostNickname: '',
  createdAt: null
})

// 나가기 상태 관리
const isLeaving = ref(false)

// 종료하기 상태 관리
const isFinishing = ref(false)

// 호스트 여부 확인
const isHost = computed(() => {
  return currentUser.value.id == studyInfo.value.hostId ||
    currentUser.value.nickname === studyInfo.value.hostNickname
})

// API에서 스터디 정보 가져오는 함수
const loadStudyInfo = async (roomId) => {
  try {
    console.log('스터디 정보 로드 시도:', roomId)

    // 백엔드 API 호출 - axios 방식으로 수정
    const response = await api.get(`/studyroom/${roomId}`)

    console.log('스터디 정보 API 응답 상태:', response.status)
    console.log('🔍 백엔드에서 받은 원본 데이터:', response.data) // 디버깅 로그 개선

    // 백엔드 DTO를 프론트엔드 형식으로 변환 - snake_case 대응
    studyInfo.value = {
      id: response.data.roomId || response.data.room_id || response.data.id,
      title: response.data.title,
      maxParticipants: response.data.maxParticipant || response.data.max_participant,
      currentParticipants: response.data.currentParticipant || response.data.current_participant,
      hostNickname: response.data.hostNickname || response.data.host_nickname,
      hostId: response.data.hostId || response.data.host_id,
      createdAt: response.data.createdAt || response.data.created_at
    }

    console.log('🔍 변환된 스터디 정보:', studyInfo.value) // 디버깅 로그 추가

  } catch (error) {
    console.error('스터디 정보 로드 중 오류:', error)
    console.error('에러 상세 정보:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status
    })

    if (error.response?.status === 401) {
      alert('로그인이 필요합니다.')
      router.push('/login')
      return
    } else if (error.response?.status === 404) {
      alert('존재하지 않는 스터디룸입니다.')
      router.push('/study')
      return
    } else if (error.response?.status === 500) {
      console.error('서버 내부 오류 발생')
      // 기본값으로 설정하여 페이지가 작동하도록 함
      setDefaultStudyInfo(roomId)
      return
    }

    // 네트워크 오류 등의 경우 기본값 설정
    setDefaultStudyInfo(roomId)
  }
}

// 기본값 설정 함수
const setDefaultStudyInfo = (roomId) => {
  studyInfo.value = {
    id: roomId,
    title: `스터디룸 #${roomId}`,
    maxParticipants: 4,
    currentParticipants: 1,
    hostNickname: '호스트',
    hostId: null, // 기본값에서는 호스트 ID를 null로 설정
    createdAt: new Date().toISOString()
  }
  console.log('기본값으로 스터디 정보 설정:', studyInfo.value)
}

// 스터디룸 종료 함수 (호스트만 사용 가능)
const finishStudyRoom = async () => {
  // 호스트 권한 확인
  if (!isHost.value) {
    alert('호스트만 스터디룸을 종료할 수 있습니다.')
    return
  }

  // 토큰 확인
  const token = localStorage.getItem('accessToken')
  if (!token) {
    alert('로그인이 필요합니다.')
    router.push('/login')
    return
  }

  // 종료 확인
  if (!confirm('정말로 스터디룸을 종료하시겠습니까?\n이 작업은 되돌릴 수 없습니다.')) {
    return
  }

  isFinishing.value = true

  try {
    console.log('스터디룸 종료 시도:', studyInfo.value.id)

    // 스터디룸 종료 API 호출
    const response = await api.patch(`/studyroom/${studyInfo.value.id}/finish`)

    console.log('종료 API 응답 상태:', response.status)

    const result = response.data
    console.log('스터디룸 종료 성공:', result)

    // WebSocket 연결 해제
    disconnectWebSocket()

    // 성공 메시지 표시 후 스터디 목록 페이지로 이동
    alert('스터디룸이 성공적으로 종료되었습니다.')
    router.push('/study')

  } catch (error) {
    console.error('스터디룸 종료 실패:', error)
    console.error('에러 상세 정보:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status
    })

    if (error.response?.status === 401) {
      alert('로그인이 필요합니다.')
      router.push('/login')
    } else if (error.response?.status === 403) {
      alert('호스트만 스터디룸을 종료할 수 있습니다.')
    } else if (error.response?.status === 500) {
      alert('서버 오류가 발생했습니다. 잠시 후 다시 시도해주세요.')
    } else {
      alert('스터디룸 종료에 실패했습니다. 다시 시도해주세요.')
    }
  } finally {
    isFinishing.value = false
  }
}

// 스터디룸 나가기 함수
const leaveStudyRoom = async () => {
  // 토큰 확인
  const token = localStorage.getItem('accessToken')
  if (!token) {
    alert('로그인이 필요합니다.')
    router.push('/login')
    return
  }

  // 나가기 확인
  if (!confirm('정말로 스터디룸에서 나가시겠습니까?')) {
    return
  }

  isLeaving.value = true

  try {
    console.log('스터디룸 나가기 시도:', studyInfo.value.id)

    // 스터디룸 나가기 API 호출 - 경로 수정
    const response = await api.delete(`/studyroom/${studyInfo.value.id}/leave`)

    console.log('나가기 API 응답 상태:', response.status)

    const result = response.data
    console.log('스터디룸 나가기 성공:', result)

    // WebSocket 연결 해제
    disconnectWebSocket()

    // 스터디 목록 페이지로 이동
    router.push('/study')

  } catch (error) {
    console.error('스터디룸 나가기 실패:', error)
    console.error('에러 상세 정보:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status
    })

    if (error.response?.status === 401) {
      alert('로그인이 필요합니다.')
      router.push('/login')
    } else if (error.response?.status === 500) {
      alert('서버 오류가 발생했습니다. 잠시 후 다시 시도해주세요.')
    } else {
      alert('스터디룸 나가기에 실패했습니다. 다시 시도해주세요.')
    }
  } finally {
    isLeaving.value = false
  }
}

// WebSocket 관련 상태
const stompClient = ref(null)
const isConnected = ref(false)

// 채팅 관련 상태
const newMessage = ref('')
const chatMessages = ref([])
const chatContainer = ref(null)

// 현재 사용자 정보 - JWT에서 추출
const currentUser = ref(getUserInfo())

// 참여자 정보 - 집중도 포함
const participants = ref([])

// 내 집중도 상태
const myFocusScore = ref(0) // 백엔드에서 받아올 값으로 초기화

// 집중도 업데이트 인터벌
let focusUpdateInterval = null

// 스터디 세션 관련 상태
const studyStartTime = ref(new Date())
const studyDuration = ref('00:00')
const todayGoalProgress = ref(0)
const focusHistory = ref([85, 78, 92, 88, 95, 82, 90, 87, 93, 89, 91, 85])
const motivationalMessage = ref('집중하고 있어요! 💪')

// 시간 기반 메시지 함수
const getTimeBasedMessage = () => {
  const hour = new Date().getHours()
  if (hour < 12) {
    return '좋은 아침! 오늘도 화이팅! ☀️'
  } else if (hour < 18) {
    return '오후에도 집중력 유지! 🌤️'
  } else {
    return '밤늦게까지 수고하세요! 🌙'
  }
}

// 스터디 정보 주기적 업데이트를 위한 변수
const updateInterval = ref(null)

// 채팅 토글 상태
const isChatVisible = ref(true)
const unreadMessageCount = ref(0)

// 헤더 자동 숨김 상태
const isHeaderVisible = ref(true)
let hideHeaderTimer = null

// 채팅 토글 함수
const toggleChat = () => {
  console.log('채팅 토글 클릭됨, 현재 상태:', isChatVisible.value)
  isChatVisible.value = !isChatVisible.value
  console.log('채팅 토글 후 상태:', isChatVisible.value)

  // 채팅창을 열었을 때 읽지 않은 메시지 카운트 초기화
  if (isChatVisible.value) {
    unreadMessageCount.value = 0
  }
}

// 헤더 표시 함수
const showHeader = () => {
  isHeaderVisible.value = true

  // 기존 타이머가 있으면 클리어
  if (hideHeaderTimer) {
    clearTimeout(hideHeaderTimer)
    hideHeaderTimer = null
  }
}

// 헤더 숨김 타이머 시작 함수
// 참가자 수 실시간 업데이트 함수
const updateParticipantCount = async () => {
  try {
    const roomId = studyInfo.value.id || route.params.id
    const response = await api.get(`/studyroom/${roomId}`)

    // 참가자 수만 업데이트 (전체 정보를 다시 로드하지 않고 효율적으로)
    const newCurrentParticipants = response.data.currentParticipant || response.data.current_participant

    if (studyInfo.value.currentParticipants !== newCurrentParticipants) {
      console.log('🔍 참가자 수 변경 감지:', studyInfo.value.currentParticipants, '->', newCurrentParticipants)
      studyInfo.value.currentParticipants = newCurrentParticipants

      // 참가자 수가 변경되었으면 참가자 목록도 다시 로드
      await loadParticipants()
    }
  } catch (error) {
    console.error('참가자 수 업데이트 중 오류:', error)
  }
}

// 실시간 업데이트 시작 함수
const startRealTimeUpdate = () => {
  // 5초마다 참가자 수 확인
  updateInterval.value = setInterval(updateParticipantCount, 5000)
  console.log('실시간 참가자 수 업데이트 시작')
}

// 실시간 업데이트 중지 함수
const stopRealTimeUpdate = () => {
  if (updateInterval.value) {
    clearInterval(updateInterval.value)
    updateInterval.value = null
    console.log('실시간 참가자 수 업데이트 중지')
  }
}

// 참여자 목록 및 집중도 로드 함수
const loadParticipants = async () => {
  try {
    const roomId = studyInfo.value.id || route.params.id
    const response = await api.get(`/studyroom/${roomId}/participants`)

    const data = response.data
    console.log('🔍 참여자 목록 원본 데이터:', data) // 디버깅 로그 추가
    console.log('🔍 현재 사용자 정보:', currentUser.value) // 디버깅 로그 추가

    // 현재 사용자 정보 업데이트 (백엔드에서 받은 실제 닉네임 사용) - snake_case 대응
    const currentParticipant = data.find(participant => {
      const participantId = participant.userId || participant.user_id
      // 타입 안전성을 위해 문자열로 비교
      return String(participantId) === String(currentUser.value.id)
    })

    if (currentParticipant) {
      currentUser.value.nickname = currentParticipant.nickname
      console.log('현재 사용자 닉네임 업데이트:', currentParticipant.nickname)
    }

    // 현재 사용자를 제외하고 다른 참여자들만 필터링 - snake_case 대응
    const filteredParticipants = data.filter(participant => {
      const participantId = participant.userId || participant.user_id
      const isCurrentUser = String(participantId) === String(currentUser.value.id)

      if (isCurrentUser) {
        console.log('🔍 현재 사용자 제외됨:', {
          participantId,
          participantName: participant.nickname,
          currentUserId: currentUser.value.id
        })
      }

      // 타입 안전성을 위해 문자열로 비교하여 현재 사용자 제외
      return !isCurrentUser
    })

    participants.value = filteredParticipants.map(participant => ({
      id: participant.userId || participant.user_id,
      name: participant.nickname,
      emoji: getRandomEmoji(),
      focusScore: participant.focusScore || participant.focus_score || 0
    }))

    console.log('🔍 변환된 참여자 목록:', participants.value) // 디버깅 로그 추가
    console.log('🔍 참여자 닉네임들:', participants.value.map(p => p.name)) // 닉네임만 추출해서 로그
    console.log('🔍 현재 사용자 ID:', currentUser.value.id) // 디버깅 로그 추가

  } catch (error) {
    console.error('참여자 목록 로드 중 오류:', error)
    console.error('에러 상세 정보:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status
    })

    if (error.response?.status === 500) {
      console.error('서버 내부 오류 발생 - 기본 참여자 데이터 사용')
    }

    setDefaultParticipants()
  }
}

// 기본 참여자 데이터 설정
const setDefaultParticipants = () => {
  participants.value = [
    {
      id: 2,
      name: '스터디러1',
      emoji: '🐝',
      focusScore: 78
    },
    {
      id: 3,
      name: '스터디러2',
      emoji: '🦋',
      focusScore: 92
    }
  ]
}

// 랜덤 이모지 생성
const getRandomEmoji = () => {
  const emojis = ['🐝', '🦋', '🐛', '🦗', '🕷️', '🦂', '🐜', '🦟']
  return emojis[Math.floor(Math.random() * emojis.length)]
}

// 백엔드로 참여자 ID 전송 함수
const sendParticipantIds = async () => {
  try {
    const roomId = studyInfo.value.id || route.params.id
    const participantIds = [currentUser.value.id, ...participants.value.map(p => p.id)]

    const response = await api.post(`/studyroom/${roomId}/participants/focus`, {
      participantIds: participantIds
    })

    const focusData = response.data
    console.log('집중도 데이터 수신:', focusData)

    // 집중도 데이터 업데이트
    updateFocusScores(focusData)

  } catch (error) {
    console.error('집중도 데이터 요청 중 오류:', error)
    console.error('에러 상세 정보:', {
      message: error.message,
      response: error.response?.data,
      status: error.response?.status
    })

    if (error.response?.status === 500) {
      console.error('집중도 데이터 서버 오류 - 기본값 사용')
      // 기본 집중도 값 사용
      myFocusScore.value = Math.floor(Math.random() * 30) + 70 // 70-100 사이 랜덤 값
    }
  }
}

// 집중도 점수 업데이트
const updateFocusScores = (focusData) => {
  console.log('집중도 업데이트 시작:', focusData)

  // 내 집중도 업데이트 - 백엔드 DTO camelCase에 맞춤
  if (focusData.myFocusScore !== undefined) {
    myFocusScore.value = focusData.myFocusScore
    
    // 집중도 히스토리 업데이트
    updateFocusHistory(focusData.myFocusScore)
    
    // 목표 달성률 업데이트
    updateTodayGoal()
    
    // 동기부여 메시지 업데이트
    updateMotivationalMessage()

    console.log('내 집중도 업데이트됨:', myFocusScore.value)
  }

  // 다른 참여자들의 집중도 업데이트 - 백엔드 DTO camelCase에 맞춤
  if (focusData.participantFocusScores) {
    participants.value.forEach(participant => {
      const focusScore = focusData.participantFocusScores[participant.id]
      if (focusScore !== undefined) {
        participant.focusScore = focusScore
        console.log(`참여자 ${participant.name} 집중도 업데이트됨:`, focusScore)
      }
    })
  }
}

// 주기적으로 집중도 업데이트
const startFocusUpdate = () => {
  // 초기 집중도 데이터 요청
  sendParticipantIds()

  // 30초마다 집중도 업데이트
  focusUpdateInterval = setInterval(() => {
    sendParticipantIds()
  }, 30000) // 30초
}

// 집중도 업데이트 중지
const stopFocusUpdate = () => {
  if (focusUpdateInterval) {
    clearInterval(focusUpdateInterval)
    focusUpdateInterval = null
  }
}

// 스터디 시간 업데이트 함수
const updateStudyDuration = () => {
  const now = new Date()
  const diff = now - studyStartTime.value
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))
  studyDuration.value = `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}`
}

// 목표 달성률 업데이트 함수
const updateTodayGoal = () => {
  // 현재 집중도를 기반으로 목표 달성률 계산 (예시)
  const baseProgress = Math.floor(myFocusScore.value * 0.8) + Math.floor(Math.random() * 20)
  todayGoalProgress.value = Math.min(baseProgress, 100)
}

// 집중도 히스토리 업데이트
const updateFocusHistory = (newScore) => {
  focusHistory.value.push(newScore)
  if (focusHistory.value.length > 12) {
    focusHistory.value.shift()
  }
}

// 동기부여 메시지 업데이트
const updateMotivationalMessage = () => {
  const messages = [
    '집중하고 있어요! 💪',
    '훌륭한 집중력이에요! ✨',
    '계속 이 조자로! 🔥',
    '최고의 성과를 내고 있어요! 🌟',
    '집중 모드 ON! 🎯',
    '멋진 학습 세션이에요! 📚'
  ]
  
  if (myFocusScore.value >= 90) {
    motivationalMessage.value = messages[Math.floor(Math.random() * 3) + 3] // 높은 집중도 메시지
  } else if (myFocusScore.value >= 70) {
    motivationalMessage.value = messages[Math.floor(Math.random() * 3)] // 일반 메시지
  } else {
    motivationalMessage.value = '조금 더 집중해보세요! 💡'
  }
}

// 차트 관련 헬퍼 함수들
const getBarColor = (score) => {
  if (score >= 90) return 'bg-green-500'
  if (score >= 75) return 'bg-orange-500'
  if (score >= 60) return 'bg-yellow-500'
  return 'bg-red-500'
}

const getChartTimeRange = () => {
  const now = new Date()
  const sixHoursAgo = new Date(now.getTime() - 6 * 60 * 60 * 1000)
  return `${sixHoursAgo.getHours().toString().padStart(2, '0')}:00 ~ ${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`
}

const getTimeLabel = (index) => {
  const now = new Date()
  const hoursAgo = Math.floor((11 - index) * 0.5) // 30분 간격으로 가정
  const time = new Date(now.getTime() - hoursAgo * 60 * 60 * 1000)
  return `${time.getHours().toString().padStart(2, '0')}:${Math.floor(time.getMinutes() / 30) * 30}`
}

const getAverageFocus = () => {
  const sum = focusHistory.value.reduce((acc, score) => acc + score, 0)
  return Math.round(sum / focusHistory.value.length)
}

const getMaxFocus = () => {
  return Math.max(...focusHistory.value)
}

const getTrendDirection = () => {
  const recent = focusHistory.value.slice(-3)
  const older = focusHistory.value.slice(-6, -3)
  const recentAvg = recent.reduce((acc, score) => acc + score, 0) / recent.length
  const olderAvg = older.reduce((acc, score) => acc + score, 0) / older.length
  
  if (recentAvg > olderAvg + 5) return '상승 📈'
  if (recentAvg < olderAvg - 5) return '하락 📉'
  return '안정 ➡️'
}

const getTrendColor = () => {
  const recent = focusHistory.value.slice(-3)
  const older = focusHistory.value.slice(-6, -3)
  const recentAvg = recent.reduce((acc, score) => acc + score, 0) / recent.length
  const olderAvg = older.reduce((acc, score) => acc + score, 0) / older.length
  
  if (recentAvg > olderAvg + 5) return 'text-green-400'
  if (recentAvg < olderAvg - 5) return 'text-red-400'
  return 'text-blue-400'
}

// STOMP WebSocket 연결 함수
const connectWebSocket = () => {
  try {
    // 수정된 WebSocket URL 사용
    const socket = new SockJS('https://i13a101.p.ssafy.io/api/spring/ws-chat')
    stompClient.value = new Client({
      webSocketFactory: () => socket,
      debug: (str) => {
        console.log('STOMP Debug:', str)
      },
      onConnect: (frame) => {
        console.log('STOMP 연결됨:', frame)
        isConnected.value = true

        // 채팅방 구독 - 백엔드 구독 경로에 맞춤
        const roomId = studyInfo.value.id || route.params.id
        stompClient.value.subscribe(`/sub/chat/room/${roomId}`, (message) => {
          const messageData = JSON.parse(message.body)
          handleIncomingMessage(messageData)
        })

        console.log(`채팅방 구독 완료: /sub/chat/room/${roomId}`)
      },
      onDisconnect: () => {
        console.log('STOMP 연결 종료됨')
        isConnected.value = false
      },
      onStompError: (frame) => {
        console.error('STOMP 오류:', frame)
        isConnected.value = false
      }
    })

    stompClient.value.activate()

  } catch (error) {
    console.error('STOMP 연결 실패:', error)
    isConnected.value = false
  }
}

// 메시지 전송
const sendMessage = async () => {
  if (!newMessage.value.trim() || !isConnected.value) return

  const roomId = studyInfo.value.id || route.params.id

  // 백엔드 ChatMessageDto에 맞는 형태로 메시지 생성
  const chatMessageDto = {
    roomId: Number(roomId), // Long 타입으로 변환
    sender: currentUser.value.nickname, // .value 추가!
    message: newMessage.value.trim()
  }

  try {
    // STOMP를 통해 메시지 전송 - 백엔드 전송 경로에 맞춤
    stompClient.value.publish({
      destination: `/app/chat/send/${roomId}`,
      body: JSON.stringify(chatMessageDto)
    })

    console.log('메시지 전송:', chatMessageDto)
    newMessage.value = ''

  } catch (error) {
    console.error('메시지 전송 실패:', error)
  }
}

// 수신 메시지 처리
const handleIncomingMessage = (messageData) => {
  console.log('메시지 수신:', messageData)

  const message = {
    id: Date.now() + Math.random(), // 고유 ID 생성
    senderNickname: messageData.sender, // 백엔드에서 sender 필드 사용
    message: messageData.message,
    timestamp: getCurrentTime() // 현재 시간으로 설정
  }

  chatMessages.value.push(message)

  // 채팅창이 닫혀있으면 읽지 않은 메시지 카운트 증가
  if (!isChatVisible.value) {
    unreadMessageCount.value += 1
  }

  scrollToBottom()
}

// 현재 시간 포맷팅 (NaN:NaN 오류 수정)
const getCurrentTime = () => {
  const now = new Date()
  const hours = now.getHours().toString().padStart(2, '0')
  const minutes = now.getMinutes().toString().padStart(2, '0')
  return `${hours}:${minutes}`
}

// 타임스탬프 포맷팅
const formatTimestamp = (timestamp) => {
  if (!timestamp) return getCurrentTime()

  // 이미 HH:MM 형식이면 그대로 반환
  if (typeof timestamp === 'string' && timestamp.includes(':')) {
    return timestamp
  }

  try {
    const date = new Date(timestamp)
    if (isNaN(date.getTime())) {
      return getCurrentTime()
    }

    const hours = date.getHours().toString().padStart(2, '0')
    const minutes = date.getMinutes().toString().padStart(2, '0')
    return `${hours}:${minutes}`
  } catch (error) {
    return getCurrentTime()
  }
}

// 채팅 스크롤 하단으로
const scrollToBottom = () => {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

// WebSocket 연결 해제
const disconnectWebSocket = () => {
  if (stompClient.value) {
    stompClient.value.deactivate()
    stompClient.value = null
  }
  isConnected.value = false
}

// 컴포넌트 마운트 시 스터디 정보 로드 및 WebSocket 연결
const roomId = route.params.id

onMounted(async () => {
  // 현재 사용자 정보 설정
  currentUser.value = getUserInfo()
  console.log('현재 사용자 정보:', currentUser.value)

  // 스터디 시작 시간 설정
  studyStartTime.value = new Date()

  // 스터디 정보를 로드
  await loadStudyInfo(roomId)

  // 참여자 목록 로드
  await loadParticipants()

  // 집중도 업데이트 시작
  startFocusUpdate()

  // 실시간 참가자 수 업데이트 시작
  startRealTimeUpdate()

  // 스터디 시간 업데이트 시작 (1분마다)
  const timeUpdateInterval = setInterval(updateStudyDuration, 60000)

  // 초기 목표 달성률 설정
  todayGoalProgress.value = Math.floor(Math.random() * 30) + 40 // 40-70% 사이

  // WebSocket 연결
  setTimeout(() => {
    connectWebSocket()
  }, 500)

  // 정리 함수에 시간 업데이트 인터벌 추가
  onUnmounted(() => {
    clearInterval(timeUpdateInterval)
  })
})

// 컴포넌트 언마운트 시 WebSocket 연결 해제 및 집중도 업데이트 중지
onUnmounted(() => {
  disconnectWebSocket()
  stopFocusUpdate()
  stopRealTimeUpdate()
})
</script>

<style scoped>
/* 전체 페이지 고정 */
body,
html {
  overflow: hidden;
  height: 100vh;
}

/* 채팅 메시지만 스크롤 가능 */
.overflow-y-auto {
  scrollbar-width: thin;
  scrollbar-color: #cbd5e0 transparent;
}

.overflow-y-auto::-webkit-scrollbar {
  width: 4px;
}

.overflow-y-auto::-webkit-scrollbar-track {
  background: transparent;
}

.overflow-y-auto::-webkit-scrollbar-thumb {
  background-color: #cbd5e0;
  border-radius: 2px;
}
</style>
