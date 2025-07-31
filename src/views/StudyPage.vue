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

    <!-- Search Section -->
    <div class="bg-white rounded-2xl shadow-lg p-6 mb-8">
      <div class="flex flex-col sm:flex-row gap-4">
        <div class="flex-1">
          <div class="relative">
            <input 
              v-model="searchKeyword"
              @keyup.enter="searchStudyRooms"
              type="text" 
              placeholder="스터디룸 제목을 검색하세요..."
              class="w-full pl-12 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent text-lg"
            >
            <div class="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400">
              🔍
            </div>
          </div>
        </div>
        <button 
          @click="searchStudyRooms"
          :disabled="isLoading"
          class="bg-orange-500 hover:bg-orange-600 text-white px-8 py-3 rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {{ isLoading ? '검색 중...' : '검색' }}
        </button>
      </div>
      
      <!-- Search Info -->
      <div v-if="searchKeyword" class="mt-4 text-sm text-gray-600 flex items-center justify-between">
        <span v-if="!isLoading">
          "{{ searchKeyword }}" 검색 결과: {{ studyList.length }}개
        </span>
        <button 
          @click="clearSearch"
          class="text-orange-600 hover:text-orange-700 font-medium text-sm underline"
        >
          검색 초기화
        </button>
      </div>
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
                required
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
                required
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
              :disabled="isCreating"
              class="flex-1 bg-orange-500 hover:bg-orange-600 text-white py-3 rounded-lg font-medium transition-colors disabled:opacity-50"
            >
              {{ isCreating ? '생성 중...' : '생성하기' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Study List -->
    <div v-if="!isLoading && studyList.length > 0" class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-for="study in studyList" :key="study.id" class="bg-white rounded-2xl shadow-lg p-6 hover:shadow-xl transition-shadow">
        <h3 class="text-xl font-bold text-gray-800 mb-2">{{ study.title }}</h3>
        <div class="space-y-2 mb-4">
          <p class="text-gray-600">
            <span class="font-medium">호스트:</span> {{ study.hostNickname || study.host }}
          </p>
          <p class="text-gray-600">
            <span class="font-medium">참여인원:</span> {{ study.currentParticipants || study.participants }}/{{ study.maxParticipants }}명
          </p>
          <p class="text-gray-600 text-sm">
            <span class="font-medium">생성일:</span> {{ formatDate(study.createdAt) }}
          </p>
        </div>
        <button 
          @click="joinStudy(study)"
          :disabled="study.currentParticipants >= study.maxParticipants"
          class="w-full py-3 rounded-lg font-medium transition-colors"
          :class="study.currentParticipants >= study.maxParticipants ? 
            'bg-gray-300 text-gray-500 cursor-not-allowed' : 
            'bg-purple-500 hover:bg-purple-600 text-white'"
        >
          {{ study.currentParticipants >= study.maxParticipants ? '참여 불가 (정원 초과)' : '스터디룸 참여하기' }}
        </button>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-for="i in 6" :key="i" class="bg-white rounded-2xl shadow-lg p-6 animate-pulse">
        <div class="h-6 bg-gray-200 rounded mb-4"></div>
        <div class="space-y-2 mb-4">
          <div class="h-4 bg-gray-200 rounded"></div>
          <div class="h-4 bg-gray-200 rounded"></div>
          <div class="h-4 bg-gray-200 rounded w-3/4"></div>
        </div>
        <div class="h-12 bg-gray-200 rounded"></div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-if="!isLoading && studyList.length === 0" class="text-center py-16">
      <div class="text-6xl mb-4">📚</div>
      <h3 class="text-xl font-bold text-gray-800 mb-2">
        {{ searchKeyword ? '검색 결과가 없습니다' : '아직 스터디룸이 없습니다' }}
      </h3>
      <p class="text-gray-600 mb-6">
        {{ searchKeyword ? '다른 키워드로 검색해보세요' : '첫 번째 스터디룸을 만들어보세요!' }}
      </p>
      <button 
        @click="showCreateStudy = true"
        class="bg-purple-500 hover:bg-purple-600 text-white px-6 py-3 rounded-lg font-medium transition-colors"
      >
        스터디룸 생성하기
      </button>
    </div>

    <!-- Error State -->
    <div v-if="error" class="text-center py-16">
      <div class="text-6xl mb-4">⚠️</div>
      <h3 class="text-xl font-bold text-gray-800 mb-2">오류가 발생했습니다</h3>
      <p class="text-gray-600 mb-6">{{ error }}</p>
      <button 
        @click="loadStudyRooms"
        class="bg-orange-500 hover:bg-orange-600 text-white px-6 py-3 rounded-lg font-medium transition-colors"
      >
        다시 시도
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

defineProps({
  user: Object
})

const emit = defineEmits(['join-study'])

// 상태 관리
const isLoading = ref(false)
const isCreating = ref(false)
const error = ref('')
const searchKeyword = ref('')
const showCreateStudy = ref(false)

// 전체 스터디 목록 (백엔드에서 가져올 데이터)
const allStudyList = ref([
  {
    id: 1,
    title: '수능 국어 스터디',
    hostNickname: '공부왕',
    currentParticipants: 3,
    maxParticipants: 6,
    createdAt: new Date().toISOString()
  },
  {
    id: 2,
    title: '토익 900점 도전',
    hostNickname: '영어마스터',
    currentParticipants: 5,
    maxParticipants: 8,
    createdAt: new Date(Date.now() - 86400000).toISOString() // 1일 전
  },
  {
    id: 3,
    title: '컴활 1급 준비',
    hostNickname: '컴퓨터천재',
    currentParticipants: 2,
    maxParticipants: 4,
    createdAt: new Date(Date.now() - 172800000).toISOString() // 2일 전
  },
  {
    id: 4,
    title: '정보처리기사 실기',
    hostNickname: '개발자꿈나무',
    currentParticipants: 4,
    maxParticipants: 6,
    createdAt: new Date(Date.now() - 259200000).toISOString() // 3일 전
  }
])

// 현재 표시되는 스터디 목록 (검색 결과 또는 전체 목록)
const studyList = ref([])

// 새 스터디 생성 폼
const newStudy = reactive({
  title: '',
  maxParticipants: 4
})

// API 기본 URL (환경에 맞게 수정)
const API_BASE_URL = 'http://localhost:8080/api/study'

// 전체 스터디룸 목록 로드 (백엔드 GET /api/study)
const loadStudyRooms = async () => {
  isLoading.value = true
  error.value = ''
  
  try {
    // 실제 API 호출
    // const response = await fetch(API_BASE_URL)
    // if (!response.ok) {
    //   throw new Error(`HTTP error! status: ${response.status}`)
    // }
    // const data = await response.json()
    // allStudyList.value = data
    // studyList.value = data
    
    // 더미데이터로 테스트 (로딩 시뮬레이션)
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    // 전체 목록을 현재 표시 목록에 복사
    studyList.value = [...allStudyList.value]
    
  } catch (err) {
    console.error('스터디룸 로드 실패:', err)
    error.value = '스터디룸을 불러오는데 실패했습니다. 다시 시도해주세요.'
  } finally {
    isLoading.value = false
  }
}

// 스터디룸 검색 (백엔드 GET /api/study?keyword=검색어)
const searchStudyRooms = async () => {
  if (!searchKeyword.value.trim()) {
    // 검색어가 없으면 전체 목록 표시
    studyList.value = [...allStudyList.value]
    return
  }
  
  isLoading.value = true
  error.value = ''
  
  try {
    // 실제 API 호출
    // const url = `${API_BASE_URL}?keyword=${encodeURIComponent(searchKeyword.value.trim())}`
    // const response = await fetch(url)
    // if (!response.ok) {
    //   throw new Error(`HTTP error! status: ${response.status}`)
    // }
    // const data = await response.json()
    // studyList.value = data
    
    // 더미데이터에서 검색 시뮬레이션
    await new Promise(resolve => setTimeout(resolve, 800))
    
    // 검색어로 필터링
    const keyword = searchKeyword.value.trim().toLowerCase()
    studyList.value = allStudyList.value.filter(study => 
      study.title.toLowerCase().includes(keyword) ||
      study.hostNickname.toLowerCase().includes(keyword)
    )
    
  } catch (err) {
    console.error('스터디룸 검색 실패:', err)
    error.value = '검색에 실패했습니다. 다시 시도해주세요.'
  } finally {
    isLoading.value = false
  }
}

// 검색 초기화
const clearSearch = () => {
  searchKeyword.value = ''
  studyList.value = [...allStudyList.value] // 전체 목록으로 복원
}

// 스터디 생성 (백엔드 POST /api/study)
const createStudy = async () => {
  if (!newStudy.title.trim() || !newStudy.maxParticipants) {
    alert('모든 필드를 입력해주세요.')
    return
  }
  
  isCreating.value = true
  
  try {
    // 실제 API 호출
    // const response = await fetch(API_BASE_URL, {
    //   method: 'POST',
    //   headers: {
    //     'Content-Type': 'application/json'
    //   },
    //   body: JSON.stringify({
    //     title: newStudy.title.trim(),
    //     maxParticipants: newStudy.maxParticipants,
    //     hostId: 1 // 현재 사용자 ID
    //   })
    // })
    // 
    // if (!response.ok) {
    //   throw new Error(`HTTP error! status: ${response.status}`)
    // }
    // 
    // const createdStudy = await response.json()
    
    // 더미데이터로 시뮬레이션
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    const createdStudy = {
      id: Date.now(),
      title: newStudy.title.trim(),
      hostNickname: '나방이', // 현재 사용자 닉네임
      currentParticipants: 1,
      maxParticipants: newStudy.maxParticipants,
      createdAt: new Date().toISOString()
    }
    
    // 전체 목록에 추가
    allStudyList.value.unshift(createdStudy)
    
    // 현재 표시 목록 업데이트
    if (!searchKeyword.value.trim()) {
      studyList.value = [...allStudyList.value]
    }
    
    // 폼 초기화
    newStudy.title = ''
    newStudy.maxParticipants = 4
    showCreateStudy.value = false
    
    // 생성된 스터디로 바로 이동
    joinStudy(createdStudy)
    
  } catch (err) {
    console.error('스터디 생성 실패:', err)
    alert('스터디 생성에 실패했습니다. 다시 시도해주세요.')
  } finally {
    isCreating.value = false
  }
}

// 스터디 참여
const joinStudy = (study) => {
  router.push(`/study/${study.id}`)
}

// 날짜 포맷팅
const formatDate = (dateString) => {
  if (!dateString) return ''
  
  const date = new Date(dateString)
  const now = new Date()
  const diffTime = now - date
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))
  
  if (diffDays === 0) {
    return '오늘'
  } else if (diffDays === 1) {
    return '어제'
  } else if (diffDays < 7) {
    return `${diffDays}일 전`
  } else {
    return date.toLocaleDateString('ko-KR', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    })
  }
}

// 컴포넌트 마운트 시 전체 스터디룸 목록 로드
onMounted(() => {
  loadStudyRooms()
})
</script>
