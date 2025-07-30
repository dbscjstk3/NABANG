<template>
  <div class="h-screen bg-gray-900 flex flex-col">
    <!-- Header -->
    <div class="bg-white shadow-md p-4 flex justify-between items-center">
      <button 
        @click="$emit('navigate', 'study')"
        class="text-gray-600 hover:text-gray-800 flex items-center space-x-2"
      >
        <span>←</span>
        <span>스터디 목록으로</span>
      </button>
      <div class="text-center">
        <h1 class="text-xl font-bold text-gray-800">{{ studyInfo?.title || '스터디룸' }}</h1>
        <p class="text-sm text-gray-600">호스트: {{ studyInfo?.host || '호스트' }} | 참여인원: {{ studyInfo?.participants || 1 }}/{{ studyInfo?.maxParticipants || 4 }}</p>
      </div>
      <button class="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg">
        나가기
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
              🎤 음소거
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
            <div v-if="participant.isMuted" class="absolute bottom-2 left-2 bg-black bg-opacity-50 text-white px-2 py-1 rounded text-xs">
              🔇 음소거
            </div>
          </div>
        </div>

        <!-- Control Bar -->
        <div class="flex justify-center space-x-4 mt-4">
          <button 
            @click="toggleMute"
            :class="isMuted ? 'bg-red-500 hover:bg-red-600' : 'bg-gray-600 hover:bg-gray-700'"
            class="text-white p-3 rounded-full transition-colors"
          >
            {{ isMuted ? '🔇' : '🎤' }}
          </button>
          <button 
            @click="toggleVideo"
            :class="isVideoOff ? 'bg-red-500 hover:bg-red-600' : 'bg-gray-600 hover:bg-gray-700'"
            class="text-white p-3 rounded-full transition-colors"
          >
            {{ isVideoOff ? '📹' : '📷' }}
          </button>
          <button class="bg-green-500 hover:bg-green-600 text-white p-3 rounded-full transition-colors">
            📱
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
        <div class="flex-1 overflow-y-auto p-4 space-y-3">
          <div v-for="message in chatMessages" :key="message.id" class="flex space-x-2">
            <div class="w-8 h-8 bg-orange-100 rounded-full flex items-center justify-center flex-shrink-0">
              <span class="text-sm">{{ message.emoji }}</span>
            </div>
            <div class="flex-1">
              <div class="flex items-center space-x-2 mb-1">
                <span class="font-medium text-sm text-gray-800">{{ message.sender }}</span>
                <span class="text-xs text-gray-500">{{ message.time }}</span>
              </div>
              <p class="text-sm text-gray-700 bg-gray-100 rounded-lg px-3 py-2">{{ message.text }}</p>
            </div>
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
            >
            <button 
              type="submit"
              class="bg-orange-500 hover:bg-orange-600 text-white px-4 py-2 rounded-lg transition-colors"
            >
              전송
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  studyInfo: Object
})

defineEmits(['navigate'])

const isMuted = ref(true)
const isVideoOff = ref(false)
const newMessage = ref('')

const participants = ref([
  { id: 1, name: '공부왕', emoji: '📚', isMuted: false },
  { id: 2, name: '집중러', emoji: '🧠', isMuted: true },
  { id: 3, name: '열공이', emoji: '✏️', isMuted: false }
])

const chatMessages = ref([
  {
    id: 1,
    sender: '공부왕',
    emoji: '📚',
    text: '안녕하세요! 오늘도 열심히 공부해봐요!',
    time: '14:30'
  },
  {
    id: 2,
    sender: '집중러',
    emoji: '🧠',
    text: '네! 오늘 목표는 3시간입니다 💪',
    time: '14:31'
  },
  {
    id: 3,
    sender: '열공이',
    emoji: '✏️',
    text: '화이팅! 같이 열심히 해요~',
    time: '14:32'
  }
])

const toggleMute = () => {
  isMuted.value = !isMuted.value
}

const toggleVideo = () => {
  isVideoOff.value = !isVideoOff.value
}

const sendMessage = () => {
  if (newMessage.value.trim()) {
    chatMessages.value.push({
      id: Date.now(),
      sender: '나방이',
      emoji: '🦋',
      text: newMessage.value.trim(),
      time: new Date().toLocaleTimeString('ko-KR', { hour: '2-digit', minute: '2-digit' })
    })
    newMessage.value = ''
  }
}
</script>
