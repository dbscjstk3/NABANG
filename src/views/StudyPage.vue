<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <div class="flex justify-between items-center mb-8">
      <h1 class="text-3xl font-bold text-gray-800">📚 스터디</h1>
      <button 
        @click="showCreateStudy = true"
        class="bg-orange-500 hover:bg-orange-600 text-white px-6 py-3 rounded-lg font-medium transition-colors"
      >
        스터디 생성하기
      </button>
    </div>

    <!-- Create Study Modal -->
    <div v-if="showCreateStudy" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white rounded-2xl p-8 max-w-md w-full mx-4">
        <h2 class="text-2xl font-bold text-gray-800 mb-6">스터디 생성하기</h2>
        <form @submit.prevent="createStudy">
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">스터디룸 제목</label>
              <input 
                v-model="newStudy.title"
                type="text" 
                class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                placeholder="스터디룸 제목을 입력하세요"
              >
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">참여자 수</label>
              <input 
                v-model="newStudy.maxParticipants"
                type="number" 
                min="2"
                max="20"
                class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                placeholder="최대 참여자 수"
              >
            </div>
          </div>
          <div class="flex space-x-4 mt-6">
            <button 
              type="button"
              @click="showCreateStudy = false"
              class="flex-1 bg-gray-300 hover:bg-gray-400 text-gray-700 py-3 rounded-lg font-medium transition-colors"
            >
              취소
            </button>
            <button 
              type="submit"
              class="flex-1 bg-orange-500 hover:bg-orange-600 text-white py-3 rounded-lg font-medium transition-colors"
            >
              생성하기
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Study List -->
    <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-for="study in studyList" :key="study.id" class="bg-white rounded-2xl shadow-lg p-6 hover:shadow-xl transition-shadow">
        <h3 class="text-xl font-bold text-gray-800 mb-2">{{ study.title }}</h3>
        <div class="space-y-2 mb-4">
          <p class="text-gray-600">
            <span class="font-medium">호스트:</span> {{ study.host }}
          </p>
          <p class="text-gray-600">
            <span class="font-medium">참여인원:</span> {{ study.participants }}/{{ study.maxParticipants }}명
          </p>
        </div>
        <button 
          @click="joinStudy(study)"
          class="w-full bg-purple-500 hover:bg-purple-600 text-white py-3 rounded-lg font-medium transition-colors"
        >
          스터디룸 참여하기
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

defineProps({
  user: Object
})

const emit = defineEmits(['navigate', 'join-study'])

const showCreateStudy = ref(false)
const newStudy = reactive({
  title: '',
  maxParticipants: 4
})

const studyList = ref([
  {
    id: 1,
    title: '수능 국어 스터디',
    host: '공부왕',
    participants: 3,
    maxParticipants: 6
  },
  {
    id: 2,
    title: '토익 900점 도전',
    host: '영어마스터',
    participants: 5,
    maxParticipants: 8
  },
  {
    id: 3,
    title: '컴활 1급 준비',
    host: '컴퓨터천재',
    participants: 2,
    maxParticipants: 4
  }
])

const createStudy = () => {
  if (newStudy.title && newStudy.maxParticipants) {
    const createdStudy = {
      id: Date.now(),
      title: newStudy.title,
      host: '나방이', // user.nickname
      participants: 1,
      maxParticipants: newStudy.maxParticipants
    }
    
    studyList.value.unshift(createdStudy)
    
    newStudy.title = ''
    newStudy.maxParticipants = 4
    showCreateStudy.value = false
    
    // 생성 후 바로 해당 스터디로 이동
    joinStudy(createdStudy)
  }
}

const joinStudy = (study) => {
  emit('join-study', study)
}
</script>
