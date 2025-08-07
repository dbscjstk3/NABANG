<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <h1 class="text-3xl font-bold text-gray-800 mb-8">🏆 랭킹</h1>

    <!-- Weekly Challenges -->
    <ChallengeProgress class="mb-8" />

    <!-- Real-time Ranking -->
    <div class="bg-white rounded-2xl shadow-lg p-6">
      <div class="flex justify-between items-center mb-6">
        <h2 class="text-2xl font-bold text-gray-800">⚡ 실시간 랭킹</h2>
        <div class="text-sm text-gray-500">
          총 {{ totalUsers }}명 중 {{ startRank }}-{{ endRank }}위
        </div>
      </div>

      <!-- 로딩 상태-->
       <div v-if="loading" class="text-center py-10 text-gray-500">
        랭킹을 불러오는 중...
       </div>
      
      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="border-b border-gray-200">
              <th class="text-left py-3 px-4 font-bold text-gray-700">등수</th>
              <th class="text-left py-3 px-4 font-bold text-gray-700">사용자</th>
              <th class="text-left py-3 px-4 font-bold text-gray-700">티어</th>
              <th class="text-left py-3 px-4 font-bold text-gray-700">일별 집중시간</th>
            </tr>
          </thead>
          <tbody>
            <tr 
              v-for="(rank, index) in paginatedRanking" 
              :key="rank.id" 
              class="border-b border-gray-100 hover:bg-orange-50 transition-colors"
            >
              <!--등수-->
              <td class="py-4 px-4">
                <div class="flex items-center">
                  <span v-if="getRealIndex(index) < 3" class="text-2xl mr-2">{{ ['🥇', '🥈', '🥉'][getRealIndex(index)] }}</span>
                  <span class="font-bold text-lg" :class="getRealIndex(index) < 3 ? 'text-orange-600' : 'text-gray-700'">
                    {{ getRealIndex(index) + 1 }}
                  </span>
                </div>
              </td>
              <!--사용자-->
              <td class="py-4 px-4">
                <span class="font-medium text-gray-800">{{ rank.username }}</span>
              </td>
              <td class="py-4 px-4">
                <div class="flex items-center space-x-2">
                  <span class="text-xl">{{ getTierEmoji(rank.tier) }}</span>
                  <span class="font-medium text-gray-700">{{ rank.tier }}</span>
                </div>
              </td>
              <!--집중시간-->
              <td class="py-4 px-4">
                <span class="font-bold text-purple-600">{{ rank.dailyFocusTime }}시간</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div class="flex items-center justify-between mt-8 pt-6 border-t border-gray-200">
        <!--이전/처음-->
        <div class="flex items-center space-x-2">
          <button 
            @click="goToPage(1)"
            :disabled="currentPage === 1"
            class="px-3 py-2 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            처음
          </button>
          <button 
            @click="previousPage"
            :disabled="currentPage === 1"
            class="px-3 py-2 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            이전
          </button>
        </div>

        <!--페이지 번호-->
        <div class="flex items-center space-x-1">
          <button 
            v-for="page in visiblePages" 
            :key="page"
            @click="goToPage(page)"
            class="px-4 py-2 rounded-lg font-medium transition-colors"
            :class="page === currentPage ? 
              'bg-orange-500 text-white shadow-md' : 
              'text-gray-700 hover:bg-gray-100 border border-gray-300'"
          >
            {{ page }}
          </button>
        </div>

        <!-- 다음/ 마지막 -->
        <div class="flex items-center space-x-2">
          <button 
            @click="nextPage"
            :disabled="currentPage === totalPages"
            class="px-3 py-2 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            다음
          </button>
          <button 
            @click="goToPage(totalPages)"
            :disabled="currentPage === totalPages"
            class="px-3 py-2 rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            마지막
          </button>
        </div>
      </div>

      <!-- Page Info -->
      <div class="text-center mt-4 text-sm text-gray-500">
        {{ currentPage }} / {{ totalPages }} 페이지
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../services/api.js'
import ChallengeProgress from '../components/ChallengeProgress.vue'

// props 제거 - 더 이상 필요 없음
// defineProps({ user: Object })

const weeklyChallenge = ref([
  {
    id: 1,
    title: '일일 공부시간 1시간 넘기',
    description: '하루에 1시간 이상 공부하기',
    icon: '⏰',
    progress: 5,
    target: 7,
    completed: false
  },
  {
    id: 2,
    title: '일일 집중도 70% 넘기',
    description: '집중도 70% 이상 달성하기',
    icon: '🧠',
    progress: 4,
    target: 7,
    completed: false
  },
  {
    id: 3,
    title: '일일 목표 달성하기',
    description: '설정한 목표 시간 달성하기',
    icon: '🎯',
    progress: 7,
    target: 7,
    completed: true
  }
])

// 더 많은 랭킹 데이터 생성
const allRanking = ref([
  
])
const loading = ref(false)

// 페이지네이션 관련 변수
const currentPage = ref(1)
const itemsPerPage = 10

// 계산된 속성들
const totalUsers = computed(() => allRanking.value.length)
const totalPages = computed(() => Math.ceil(totalUsers.value / itemsPerPage))
const startRank = computed(() => (currentPage.value - 1) * itemsPerPage + 1)
const endRank = computed(() => Math.min(currentPage.value * itemsPerPage, totalUsers.value))

const paginatedRanking = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  return allRanking.value.slice(start, start + itemsPerPage)
})

const visiblePages = computed(() => {
  const pages = []
  const maxVisible = 5
  let start = Math.max(1, currentPage.value - Math.floor(maxVisible / 2))
  let end = Math.min(totalPages.value, start + maxVisible - 1)
  
  if (end - start + 1 < maxVisible) {
    start = Math.max(1, end - maxVisible + 1)
  }
  
  for (let i = start; i <= end; i++) {
    pages.push(i)
  }
  
  return pages
})

// 실제 API에서 랭킹 불러오기
async function loadRanking() {
  loading.value = true
  try {
    const res = await api.get('/ranking/study-time', {params: {top_n: 1000}})
    console.log('랭킹 API 응답 데이터:', res.data)
    allRanking.value = res.data.map(item => ({
      id: item.user_id ?? item.deviceId ?? item.userId,
      username: `사용자 ${item.user_id ?? item.deviceId ?? item.userId}`,  
      tier: item.tier ?? '알',
      dailyFocusTime: item.study_time ?? item.studyTime
    }))
  } catch (e) {
    console.error('랭킹 조회 실패', e)
  } finally {
    loading.value = false
  }
}

// 페이지네이션 함수들
const goToPage = (page) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
  }
}

const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
  }
}

const previousPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
  }
}

const getRealIndex = (index) => {
  return (currentPage.value - 1) * itemsPerPage + index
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

onMounted(loadRanking)
</script>
