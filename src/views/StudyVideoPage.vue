<template>
  <div class="h-screen bg-gray-900 flex flex-col">
         <!-- Header -->
     <div class="bg-white shadow-md p-4 flex justify-between items-center">
       <!-- 좌측: 종료하기 버튼 (호스트만 표시) -->
       <div class="w-20">
         <button 
           v-if="isHost"
           @click="finishStudyRoom"
           :disabled="isFinishing"
           class="bg-red-600 hover:bg-red-700 text-white px-3 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm"
         >
           {{ isFinishing ? '종료 중...' : '종료하기' }}
         </button>
       </div>
       
       <div class="text-center flex-1">
         <h1 class="text-xl font-bold text-gray-800">{{ studyInfo.title || '스터디룸' }}</h1>
         <p class="text-sm text-gray-600">
           호스트: {{ studyInfo.hostNickname || '호스트' }} | 
           참여인원: {{ studyInfo.currentParticipants || 1 }}/{{ studyInfo.maxParticipants || 4 }}
         </p>
       </div>
       
       <button 
         @click="leaveStudyRoom"
         :disabled="isLeaving"
         class="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
       >
         {{ isLeaving ? '나가는 중...' : '나가기' }}
       </button>
     </div>

    <div class="flex-1 flex">
      <!-- Main Focus Area -->
      <div class="flex-1 p-4">
        <!-- Focus Cards Container -->
        <div class="h-full flex flex-col">
          <!-- Current User Focus Card -->
          <div class="bg-gray-800 rounded-lg shadow-lg p-6 flex items-center justify-center border border-gray-700 mb-4">
            <div class="w-20 h-20 bg-orange-500 rounded-full flex items-center justify-center mr-6">
              <span class="text-3xl">🦋</span>
            </div>
            <div class="flex-1">
              <h3 class="text-xl font-bold text-white mb-2">{{ currentUser.nickname }} (나)</h3>
              
              <!-- Focus Score -->
              <div class="flex items-center space-x-4">
                <div class="text-center">
                  <div class="text-2xl font-bold text-orange-400 mb-1">{{ myFocusScore }}점</div>
                  <div class="text-sm text-gray-400">집중도</div>
                </div>
                
                <!-- Progress Bar -->
                <div class="flex-1 bg-gray-700 rounded-full h-4">
                  <div 
                    class="bg-orange-500 h-4 rounded-full transition-all duration-500"
                    :style="{ width: `${myFocusScore}%` }"
                  ></div>
                </div>
              </div>
            </div>
          </div>

          <!-- Other Participants Focus Cards -->
          <div class="flex-1">
            <h4 class="text-lg font-bold text-white mb-4">다른 참여자들</h4>
            <div class="flex space-x-4 overflow-x-auto pb-4">
              <div 
                v-for="participant in participants" 
                :key="participant.id" 
                class="bg-gray-800 rounded-lg shadow-lg p-4 flex flex-col items-center justify-center border border-gray-700 min-w-[200px] flex-shrink-0"
              >
                <div class="w-16 h-16 bg-purple-500 rounded-full flex items-center justify-center mb-3">
                  <span class="text-2xl">{{ participant.emoji }}</span>
                </div>
                <h3 class="text-base font-bold text-white mb-3 text-center">{{ participant.name }}</h3>
                
                <!-- Focus Score -->
                <div class="text-center mb-3">
                  <div class="text-xl font-bold text-purple-400 mb-1">{{ participant.focusScore || 0 }}점</div>
                  <div class="text-xs text-gray-400">집중도</div>
                </div>
                
                <!-- Progress Bar -->
                <div class="w-full bg-gray-700 rounded-full h-2">
                  <div 
                    class="bg-purple-500 h-2 rounded-full transition-all duration-500"
                    :style="{ width: `${participant.focusScore || 0}%` }"
                  ></div>
                </div>
              </div>

              <!-- Empty State -->
              <div v-if="participants.length === 0" class="bg-gray-800 rounded-lg shadow-lg p-4 flex flex-col items-center justify-center border border-gray-700 min-w-[200px] flex-shrink-0">
                <div class="w-16 h-16 bg-gray-600 rounded-full flex items-center justify-center mb-3">
                  <span class="text-2xl text-gray-400">👥</span>
                </div>
                <h3 class="text-base font-bold text-gray-400 mb-2 text-center">대기 중</h3>
                <p class="text-xs text-gray-500 text-center">다른 참여자가 들어올 예정입니다!</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Chat Area (Smaller) -->
      <div class="w-96 bg-white border-l border-gray-200 flex flex-col">
        <!-- Chat Header -->
        <div class="p-4 border-b border-gray-200">
          <h3 class="font-bold text-gray-800">💬 채팅</h3>
          <div class="text-xs mt-1" :class="isConnected ? 'text-green-600' : 'text-red-600'">
            {{ isConnected ? '🟢 연결됨' : '🔴 연결 중...' }}
          </div>
        </div>

        <!-- Chat Messages -->
        <div 
          ref="chatContainer"
          class="flex-1 overflow-y-auto p-4 space-y-3"
        >
          <div v-for="message in chatMessages" :key="message.id" class="space-y-2">
            <div class="flex space-x-2">
              <div class="flex-1">
                <div class="flex items-center justify-between mb-1">
                  <span class="font-medium text-sm text-gray-800">{{ message.senderNickname }}</span>
                  <span class="text-xs text-gray-500">{{ formatTimestamp(message.timestamp) }}</span>
                </div>
                <p class="text-sm text-gray-700 bg-gray-100 rounded-lg px-3 py-2 break-words">{{ message.message }}</p>
              </div>
            </div>
          </div>
          
          <!-- 메시지가 없을 때 -->
          <div v-if="chatMessages.length === 0" class="text-center text-gray-400 py-8">
            <p>아직 메시지가 없습니다.</p>
            <p class="text-xs mt-1">첫 메시지를 보내보세요! 👋</p>
          </div>
        </div>

        <!-- Chat Input -->
        <div class="p-4 border-t border-gray-200">
          <form @submit.prevent="sendMessage" class="flex space-x-2">
            <input 
              v-model="newMessage"
              type="text" 
              placeholder="메시지를 입력하세요..."
              class="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent text-sm"
              maxlength="500"
              :disabled="!isConnected"
            >
            <button 
              type="submit"
              :disabled="!newMessage.trim() || !isConnected"
              class="bg-orange-500 hover:bg-orange-600 text-white px-4 py-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              전송
            </button>
          </form>
          <div class="text-xs text-gray-400 mt-1 text-right">
            {{ newMessage.length }}/500
          </div>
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
    const response = await api.delete(`/studyroom/${studyInfo.value.id}/finish`)
    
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

// 스터디 정보 주기적 업데이트를 위한 변수
const updateInterval = ref(null)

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

// STOMP WebSocket 연결 함수
const connectWebSocket = () => {
  try {
    // 수정된 WebSocket URL 사용
    const socket = new SockJS('http://i13a101.p.ssafy.io/api/spring/ws-chat')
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

  // 스터디 정보를 로드
  await loadStudyInfo(roomId)
  
  // 참여자 목록 로드
  await loadParticipants()
  
  // 집중도 업데이트 시작
  startFocusUpdate()
  
  // 실시간 참가자 수 업데이트 시작
  startRealTimeUpdate()

  // WebSocket 연결
  setTimeout(() => {
    connectWebSocket()
  }, 500)
})

// 컴포넌트 언마운트 시 WebSocket 연결 해제 및 집중도 업데이트 중지
onUnmounted(() => {
  disconnectWebSocket()
  stopFocusUpdate()
  stopRealTimeUpdate()
})
</script>
