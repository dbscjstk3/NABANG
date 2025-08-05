<template>
  <div class="h-screen bg-gray-900 flex flex-col">
    <!-- Header -->
    <div class="bg-white shadow-md p-4 flex justify-between items-center">
      <div class="w-20"></div> <!-- 좌측 공간 확보 (뒤로가기 버튼 제거됨) -->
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
      <!-- Video Area -->
      <div class="flex-1 p-4">
        <!-- Main Video Grid -->
        <div class="grid grid-cols-2 lg:grid-cols-3 gap-4 h-full">
          <!-- My Video -->
          <div class="relative bg-gray-800 rounded-lg overflow-hidden">
            <div class="absolute inset-0 flex items-center justify-center">
              <div class="text-center text-white">
                <div class="w-20 h-20 bg-orange-500 rounded-full flex items-center justify-center mx-auto mb-2">
                  <span class="text-2xl">🦋</span>
                </div>
                <p class="font-medium">나방이 (나)</p>
              </div>
            </div>
            <div class="absolute bottom-2 left-2 bg-black bg-opacity-50 text-white px-2 py-1 rounded text-xs">
              {{ isVideoOff ? '📷 카메라 OFF' : '📹 카메라 ON' }}
            </div>
          </div>

          <!-- Other Participants -->
          <div v-for="participant in participants" :key="participant.id" class="relative bg-gray-800 rounded-lg overflow-hidden">
            <div class="absolute inset-0 flex items-center justify-center">
              <div class="text-center text-white">
                <div class="w-20 h-20 bg-purple-500 rounded-full flex items-center justify-center mx-auto mb-2">
                  <span class="text-2xl">{{ participant.emoji }}</span>
                </div>
                <p class="font-medium">{{ participant.name }}</p>
              </div>
            </div>
            <div class="absolute bottom-2 left-2 bg-black bg-opacity-50 text-white px-2 py-1 rounded text-xs">
              {{ participant.cameraOn ? '📹 카메라 ON' : '📷 카메라 OFF' }}
            </div>
          </div>
        </div>

        <!-- Control Bar -->
        <div class="flex justify-center mt-4">
          <button 
            @click="toggleVideo"
            :class="isVideoOff ? 'bg-red-500 hover:bg-red-600' : 'bg-green-500 hover:bg-green-600'"
            class="text-white px-4 py-2 rounded-lg transition-colors font-medium text-sm"
          >
            {{ isVideoOff ? '📷 카메라 켜기' : '📹 카메라 끄기' }}
          </button>
        </div>
      </div>

      <!-- Chat Area -->
      <div class="w-80 bg-white border-l border-gray-200 flex flex-col">
        <!-- Chat Header -->
        <div class="p-4 border-b border-gray-200">
          <h3 class="font-bold text-gray-800">💬 채팅</h3>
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
                  <span class="text-xs text-gray-500">{{ message.timestamp }}</span>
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
            >
            <button 
              type="submit"
              :disabled="!newMessage.trim()"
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
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

// JWT 토큰 가져오기 함수
const getAuthToken = () => {
  return localStorage.getItem('accessToken') || localStorage.getItem('token') || localStorage.getItem('jwt')
}

// 인증 헤더 생성 함수
const getAuthHeaders = () => {
  const token = getAuthToken()
  const headers = {
    'Content-Type': 'application/json'
  }
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }
  
  return headers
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

// API에서 스터디 정보 가져오는 함수
const loadStudyInfo = async (roomId) => {
  try {
    console.log('스터디 정보 로드 시도:', roomId)
    
    // 백엔드 API 호출
    const response = await fetch(`http://localhost:8080/api/spring/studyroom/${roomId}`, {
      method: 'GET',
      headers: getAuthHeaders()
    })
    
    console.log('스터디 정보 API 응답 상태:', response.status)
    
    if (response.ok) {
      const backendData = await response.json()
      console.log('백엔드에서 받은 데이터:', backendData)
      
      // 백엔드 DTO를 프론트엔드 형식으로 변환
      studyInfo.value = {
        id: backendData.roomId,
        title: backendData.title,
        maxParticipants: backendData.maxParticipant,
        currentParticipants: backendData.currentParticipant,
        hostNickname: backendData.hostNickname, // 실제 호스트 닉네임 사용
        createdAt: backendData.createdAt
      }
      
      console.log('스터디 정보 로드 성공:', studyInfo.value)
      
    } else {
      console.error(`스터디 정보 API 오류: ${response.status}`)
      
      if (response.status === 401) {
        alert('로그인이 필요합니다.')
        router.push('/login')
        return
      } else if (response.status === 404) {
        alert('존재하지 않는 스터디룸입니다.')
        router.push('/study')
        return
      }
      
      // 기본값 설정 (API 오류 시)
      setDefaultStudyInfo(roomId)
    }
    
  } catch (error) {
    console.error('스터디 정보 로드 중 오류:', error)
    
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
    createdAt: new Date().toISOString()
  }
  console.log('기본값으로 스터디 정보 설정:', studyInfo.value)
}

// 스터디룸 나가기 함수
const leaveStudyRoom = async () => {
  // 토큰 확인
  const token = getAuthToken()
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
    
    // 스터디룸 나가기 API 호출
    const response = await fetch(`http://localhost:8080/api/spring/studyroom/${studyInfo.value.id}/leave`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    })
    
    console.log('나가기 API 응답 상태:', response.status)
    
    if (!response.ok) {
      if (response.status === 401) {
        alert('로그인이 필요합니다.')
        router.push('/login')
        return
      } else if (response.status === 404) {
        alert('존재하지 않는 스터디룸입니다.')
      } else {
        const errorText = await response.text()
        console.error('나가기 API 에러 응답:', errorText)
        throw new Error(`HTTP error! status: ${response.status}`)
      }
    } else {
      const result = await response.text()
      console.log('스터디룸 나가기 성공:', result)
      
      // WebSocket 연결 해제
      disconnectWebSocket()
      
      // 스터디 목록 페이지로 이동
      router.push('/study')
    }
    
  } catch (error) {
    console.error('스터디룸 나가기 실패:', error)
    alert('스터디룸 나가기에 실패했습니다. 다시 시도해주세요.')
  } finally {
    isLeaving.value = false
  }
}

// 비디오 관련 상태
const isVideoOff = ref(false)

// WebSocket 관련 상태
const ws = ref(null)
const isConnected = ref(false)

// 채팅 관련 상태
const newMessage = ref('')
const chatMessages = ref([])
const chatContainer = ref(null)

// 현재 사용자 정보 (실제로는 로그인 정보에서 가져와야 함)
const currentUser = {
  id: 1, // Long 타입 ID
  nickname: '나방이'
}

// 참여자 정보 - 더미 데이터 제거
const participants = ref([])

// WebSocket 연결 함수
const connectWebSocket = () => {
  try {
    // WebSocket 서버 URL (실제 서버 주소로 변경 필요)
    const wsUrl = `ws://localhost:8080/chat/${studyInfo.value.id || route.params.id}`
    ws.value = new WebSocket(wsUrl)
    
    ws.value.onopen = () => {
      console.log('WebSocket 연결됨')
      isConnected.value = true
      loadChatHistory() // Redis에서 채팅 히스토리 로드
    }
    
    ws.value.onmessage = (event) => {
      try {
        const messageData = JSON.parse(event.data)
        handleIncomingMessage(messageData)
      } catch (error) {
        console.error('메시지 파싱 오류:', error)
      }
    }
    
    ws.value.onclose = () => {
      console.log('WebSocket 연결 종료됨')
      isConnected.value = false
      
      // 재연결 시도 (5초 후)
      setTimeout(() => {
        if (!isConnected.value) {
          connectWebSocket()
        }
      }, 5000)
    }
    
    ws.value.onerror = (error) => {
      console.error('WebSocket 오류:', error)
      isConnected.value = false
    }
    
  } catch (error) {
    console.error('WebSocket 연결 실패:', error)
    isConnected.value = false
  }
}

// Redis에서 채팅 히스토리 로드
const loadChatHistory = async () => {
  try {
    // Redis에서 채팅 히스토리 가져오기
    const response = await fetch(`/api/chat/redis/history/${studyInfo.value.id}`)
    if (response.ok) {
      const history = await response.json()
      chatMessages.value = history.map(msg => ({
        id: msg.id || Date.now(),
        senderNickname: msg.senderNickname,
        message: msg.message,
        timestamp: formatTimestamp(msg.timestamp)
      }))
      scrollToBottom()
    }
  } catch (error) {
    console.error('Redis 채팅 히스토리 로드 실패:', error)
  }
}

// 수신 메시지 처리
const handleIncomingMessage = (messageData) => {
  const message = {
    id: messageData.id || Date.now(),
    senderNickname: messageData.senderNickname,
    message: messageData.message,
    timestamp: formatTimestamp(messageData.timestamp)
  }
  
  chatMessages.value.push(message)
  scrollToBottom()
}

// 메시지 전송
const sendMessage = async () => {
  if (!newMessage.value.trim()) return
  
  // 백엔드 DTO에 맞는 형태로 메시지 생성
  const chatMessageDto = {
    roomId: studyInfo.value.id, // Long 타입
    senderID: currentUser.id, // Long 타입
    message: newMessage.value.trim()
    // timestamp는 백엔드에서 자동 생성
  }
  
  try {
    // WebSocket으로 메시지 전송 (Redis에 저장됨)
    if (ws.value && ws.value.readyState === WebSocket.OPEN) {
      ws.value.send(JSON.stringify(chatMessageDto))
    }
    
    newMessage.value = ''
    
  } catch (error) {
    console.error('메시지 전송 실패:', error)
  }
}

// 타임스탬프 포맷팅
const formatTimestamp = (timestamp) => {
  if (!timestamp) return getCurrentTime()
  
  const date = new Date(timestamp)
  const hours = date.getHours().toString().padStart(2, '0')
  const minutes = date.getMinutes().toString().padStart(2, '0')
  return `${hours}:${minutes}`
}

// 현재 시간 포맷팅
const getCurrentTime = () => {
  const now = new Date()
  const hours = now.getHours().toString().padStart(2, '0')
  const minutes = now.getMinutes().toString().padStart(2, '0')
  return `${hours}:${minutes}`
}

// 채팅 스크롤 하단으로
const scrollToBottom = () => {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

// 비디오 토글
const toggleVideo = () => {
  isVideoOff.value = !isVideoOff.value
}

// WebSocket 연결 해제
const disconnectWebSocket = () => {
  if (ws.value) {
    ws.value.close()
    ws.value = null
  }
  isConnected.value = false
}

// 컴포넌트 마운트 시 스터디 정보 로드 및 WebSocket 연결
const roomId = route.params.id

onMounted(async () => {
  // 스터디 정보를 먼저 로드한 후 WebSocket 연결
  await loadStudyInfo(roomId)
  connectWebSocket()
})

// 컴포넌트 언마운트 시 WebSocket 연결 해제
onUnmounted(() => {
  disconnectWebSocket()
})
</script>
