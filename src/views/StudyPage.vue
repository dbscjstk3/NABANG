<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <!-- Header -->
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
          class="bg-orange-500 hover:bg-orange-600 text-white px-8 py-3 rounded-lg font-medium transition-colors"
        >
          검색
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
              class="flex-1 bg-orange-500 hover:bg-orange-600 text-white py-3 rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {{ isCreating ? '생성 중...' : '생성하기' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- Success Message -->
    <div v-if="showSuccessMessage" class="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
      <div class="flex items-center">
        <div class="text-green-600 mr-3">✅</div>
        <div>
          <h3 class="text-green-800 font-medium">스터디룸이 성공적으로 생성되었습니다!</h3>
          <p class="text-green-700 text-sm mt-1">아래 목록에서 생성된 스터디룸을 확인하세요.</p>
        </div>
      </div>
    </div>

    <!-- Study List -->
    <div v-if="studyList.length > 0" class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-for="study in studyList" :key="study.id" class="bg-white rounded-2xl shadow-lg p-6 hover:shadow-xl transition-shadow">
        <h3 class="text-xl font-bold text-gray-800 mb-2">{{ study.title }}</h3>
        <div class="space-y-2 mb-4">
          <p class="text-gray-600">
            <span class="font-medium">참여인원:</span> {{ study.currentParticipants }}/{{ study.maxParticipants }}명
          </p>
          <p class="text-gray-600 text-sm">
            <span class="font-medium">생성일:</span> {{ formatDate(study.createdAt) }}
          </p>
        </div>
        <button 
          @click="joinStudy(study)"
          :disabled="study.currentParticipants >= study.maxParticipants || joiningStudyId === study.id"
          class="w-full py-3 rounded-lg font-medium transition-colors"
          :class="study.currentParticipants >= study.maxParticipants ? 
            'bg-gray-300 text-gray-500 cursor-not-allowed' : 
            joiningStudyId === study.id ? 
            'bg-orange-400 text-white cursor-not-allowed' :
            'bg-purple-500 hover:bg-purple-600 text-white'"
        >
          {{ 
            study.currentParticipants >= study.maxParticipants ? '참여 불가 (정원 초과)' : 
            joiningStudyId === study.id ? '참여 중...' :
            '스터디룸 참여하기' 
          }}
        </button>
      </div>
    </div>

    <!-- Empty State -->
    <div v-if="studyList.length === 0 && !isLoading" class="text-center py-16">
      <div class="text-6xl mb-4">📚</div>
      <h3 class="text-xl font-bold text-gray-800 mb-2">
        {{ hasSearched ? '검색 결과가 없습니다' : '아직 스터디룸이 없습니다' }}
      </h3>
      <p class="text-gray-600 mb-6">
        {{ hasSearched ? '다른 키워드로 검색해보세요.' : '첫 번째 스터디룸을 만들어보세요!' }}
      </p>
      <button 
        v-if="!hasSearched"
        @click="showCreateStudy = true"
        class="bg-orange-500 hover:bg-orange-600 text-white px-6 py-3 rounded-lg font-medium transition-colors"
      >
        스터디룸 생성하기
      </button>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="text-center py-16">
      <div class="text-4xl mb-4">⏳</div>
      <p class="text-gray-600">스터디룸 목록을 불러오는 중...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api.js'


const router = useRouter()

// 상태 관리
const searchKeyword = ref('')
const showCreateStudy = ref(false)
const hasSearched = ref(false)
const isCreating = ref(false)
const isLoading = ref(false)
const showSuccessMessage = ref(false)
const joiningStudyId = ref(null) // 참여 중인 스터디 ID 추적

// 스터디 목록
const studyList = ref([])

// 새 스터디 생성 폼
const newStudy = reactive({
  title: '',
  maxParticipants: 4
})

// 백엔드 응답 데이터를 프론트엔드 형식으로 변환
const transformStudyData = (backendData) => {
  return backendData.map(study => {
    console.log('🔍 변환 전 스터디 데이터:', study) // 디버깅 로그 추가

    // 각 필드를 개별적으로 처리
    const id = study.room_id ?? study.roomId ?? study.id ?? study.studyroom_id ?? study.studyroom_id ?? study.study_id
    const title = study.title ?? ''
    const maxParticipants = study.max_participant ?? study.maxParticipant ?? study.maxParticipants ?? study.max_participants ?? 0
    const currentParticipants = study.current_participant ?? study.currentParticipant ?? study.currentParticipants ?? study.current_participants ?? 0
    const createdAt = study.created_at ?? study.createdAt ?? null

    const transformed = {
      id,
      title,
      maxParticipants,
      currentParticipants,
      createdAt
    }

    console.log('🔍 변환 후 스터디 데이터:', transformed) // 디버깅 로그 추가
    console.log('🔍 currentParticipants 상세:', {
      'study.current_participant': study.current_participant,
      'study.currentParticipant': study.currentParticipant,
      'final currentParticipants': currentParticipants
    })
    return transformed
  })
}

// 전체 스터디룸 목록 로드
const loadStudyRooms = async () => {
  isLoading.value = true
  try {
    const res = await api.get('/studyroom')
    console.log('🔍 서버 응답 전체:', res.data) // 디버깅 로그 추가

    const payload = Array.isArray(res.data) ? res.data : (res.data?.data ?? res.data?.result ?? [])
    console.log('🔍 추출된 payload:', payload) // 디버깅 로그 추가

    studyList.value = transformStudyData(payload)
    console.log('🔍 변환된 studyList:', studyList.value) // 디버깅 로그 추가
  } catch (error) {
    console.error('스터디룸 로드 실패:', error)
    studyList.value = []
  } finally {
    isLoading.value = false
  }
}

// 스터디룸 검색
const searchStudyRooms = async () => {
  hasSearched.value = true
  isLoading.value = true
  
  try {
    const keyword = searchKeyword.value.trim()
    const res = await api.get('/studyroom', {
      params: keyword ? { keyword } : undefined
    })
    const payload = Array.isArray(res.data) ? res.data : (res.data?.data ?? res.data?.result ?? [])
    studyList.value = transformStudyData(payload)
    
  } catch (error) {
    console.error('스터디룸 검색 실패:', error)
    studyList.value = []
  } finally {
    isLoading.value = false
  }
}

// 성공 메시지 표시 함수
const showSuccessNotification = () => {
  showSuccessMessage.value = true
  
  // 3초 후 메시지 숨기기
  setTimeout(() => {
    showSuccessMessage.value = false
  }, 3000)
}

// 스터디 생성
const createStudy = async () => {
  if (!newStudy.title.trim() || !newStudy.maxParticipants) {
    alert('모든 필드를 입력해주세요.')
    return
  }
  
  isCreating.value = true
  
  try {
    const requestData = {
      title: newStudy.title.trim(),
      max_participant: newStudy.maxParticipants, // snake_case로 변경
      maxParticipant: newStudy.maxParticipants    // camelCase도 함께 보내서 호환성 확보
    }
    console.log('🔍 스터디 생성 요청 데이터:', requestData) // 디버깅 로그 추가

    const res = await api.post('/studyroom', requestData)
    const created = res.data?.data ?? res.data
    console.log('🔍 스터디 생성 성공:', created)

    newStudy.title = ''
    newStudy.maxParticipants = 4
    showCreateStudy.value = false
    showSuccessNotification()
    hasSearched.value = false
    searchKeyword.value = ''
    await loadStudyRooms()
    
  } catch (error) {
    console.error('🔍 스터디 생성 실패 상세:', error.response?.data || error.message) // 상세 에러 로그
    if (error.response?.status === 401) {
      alert('로그인이 필요합니다.')
      router.push('/login')
      return
    }
    alert('스터디 생성에 실패했습니다. 다시 시도해주세요.')
  } finally {
    isCreating.value = false
  }
}

// 스터디 참여
const joinStudy = async (study) => {
  // 토큰 확인
  const token =
    localStorage.getItem('accessToken') ||
    localStorage.getItem('authToken') ||
    localStorage.getItem('token') ||
    localStorage.getItem('jwt')
  if (!token) {
    alert('로그인이 필요합니다.')
    router.push('/login')
    return
  }

  joiningStudyId.value = study.id // 참여 중 상태 표시
  
  try {
    console.log('스터디 참여 시도:', study.id)
    console.log('사용 중인 토큰:', token ? '토큰 있음' : '토큰 없음')

    // 스터디룸 참여 API 호출
    const res = await api.post(`/studyroom/${study.id}/join`)
    console.log('API 응답 상태:', res.status)
    console.log('스터디룸 참여 성공:', res.data)
    router.push(`/study/${study.id}`)

  } catch (error) {

    console.error('스터디룸 참여 실패:', error)

    if (error.response?.status === 401) {
      alert('로그인이 필요합니다.')
      router.push('/login')
    } else if (error.response?.status === 400) {
      alert('이미 참여 중인 스터디룸이거나 정원이 초과되었습니다.')
    } else {
      alert('스터디룸 참여에 실패했습니다. 다시 시도해주세요.')
    }

  } finally {
    joiningStudyId.value = null
  }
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
