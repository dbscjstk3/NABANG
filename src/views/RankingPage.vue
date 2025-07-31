<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
    <h1 class="text-3xl font-bold text-gray-800 mb-8">🏆 랭킹</h1>

    <!-- Weekly Challenges -->
    <div class="bg-white rounded-2xl shadow-lg p-6 mb-8">
      <h2 class="text-2xl font-bold text-gray-800 mb-6">🎯 이번주 도전과제</h2>
      <div class="grid md:grid-cols-3 gap-6">
        <div v-for="challenge in weeklyChallenge" :key="challenge.id" class="text-center">
          <div class="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-3" :class="challenge.completed ? 'bg-green-100' : 'bg-orange-100'">
            <span class="text-2xl">{{ challenge.completed ? '✅' : challenge.icon }}</span>
          </div>
          <h3 class="font-bold text-gray-800 mb-2">{{ challenge.title }}</h3>
          <p class="text-sm text-gray-600">{{ challenge.description }}</p>
          <div class="mt-2">
            <span class="text-sm font-medium" :class="challenge.completed ? 'text-green-600' : 'text-orange-600'">
              {{ challenge.completed ? '완료!' : `${challenge.progress}/${challenge.target}` }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Real-time Ranking -->
    <div class="bg-white rounded-2xl shadow-lg p-6">
      <div class="flex justify-between items-center mb-6">
        <h2 class="text-2xl font-bold text-gray-800">⚡ 실시간 랭킹</h2>
        <div class="text-sm text-gray-500">
          총 {{ totalUsers }}명 중 {{ startRank }}-{{ endRank }}위
        </div>
      </div>
      
      <div class="overflow-x-auto">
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
            <tr v-for="(rank, index) in paginatedRanking" :key="rank.id" class="border-b border-gray-100 hover:bg-orange-50 transition-colors">
              <td class="py-4 px-4">
                <div class="flex items-center">
                  <span v-if="getRealIndex(index) < 3" class="text-2xl mr-2">{{ ['🥇', '🥈', '🥉'][getRealIndex(index)] }}</span>
                  <span class="font-bold text-lg" :class="getRealIndex(index) < 3 ? 'text-orange-600' : 'text-gray-700'">
                    {{ getRealIndex(index) + 1 }}
                  </span>
                </div>
              </td>
              <td class="py-4 px-4">
                <span class="font-medium text-gray-800">{{ rank.username }}</span>
              </td>
              <td class="py-4 px-4">
                <div class="flex items-center space-x-2">
                  <span class="text-xl">{{ getTierEmoji(rank.tier) }}</span>
                  <span class="font-medium text-gray-700">{{ rank.tier }}</span>
                </div>
              </td>
              <td class="py-4 px-4">
                <span class="font-bold text-purple-600">{{ rank.dailyFocusTime }}시간</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div class="flex items-center justify-between mt-8 pt-6 border-t border-gray-200">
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
import { ref, computed } from 'vue'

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
  { id: 1, username: '공부신', tier: '팅커벨', dailyFocusTime: 8.5 },
  { id: 2, username: '집중왕', tier: '나방', dailyFocusTime: 7.2 },
  { id: 3, username: '열공러', tier: '나방', dailyFocusTime: 6.8 },
  { id: 4, username: '스터디킹', tier: '번데기', dailyFocusTime: 6.1 },
  { id: 5, username: '공부벌레', tier: '번데기', dailyFocusTime: 5.9 },
  { id: 6, username: '나방이', tier: '번데기', dailyFocusTime: 4.5 },
  { id: 7, username: '애벌레짱', tier: '애벌레', dailyFocusTime: 4.2 },
  { id: 8, username: '새싹이', tier: '애벌레', dailyFocusTime: 3.8 },
  { id: 9, username: '초보자', tier: '알', dailyFocusTime: 2.1 },
  { id: 10, username: '시작이', tier: '알', dailyFocusTime: 1.5 },
  // 추가 데이터
  { id: 11, username: '도전자', tier: '애벌레', dailyFocusTime: 3.7 },
  { id: 12, username: '열심이', tier: '번데기', dailyFocusTime: 5.2 },
  { id: 13, username: '꾸준이', tier: '나방', dailyFocusTime: 6.3 },
  { id: 14, username: '집중러', tier: '애벌레', dailyFocusTime: 4.1 },
  { id: 15, username: '노력왕', tier: '번데기', dailyFocusTime: 5.8 },
  { id: 16, username: '성실이', tier: '알', dailyFocusTime: 2.8 },
  { id: 17, username: '끈기왕', tier: '애벌레', dailyFocusTime: 3.9 },
  { id: 18, username: '목표달성', tier: '나방', dailyFocusTime: 6.7 },
  { id: 19, username: '최선이', tier: '번데기', dailyFocusTime: 5.1 },
  { id: 20, username: '파이팅', tier: '알', dailyFocusTime: 2.3 },
  { id: 21, username: '학습왕', tier: '팅커벨', dailyFocusTime: 8.1 },
  { id: 22, username: '집중력', tier: '나방', dailyFocusTime: 6.9 },
  { id: 23, username: '꿈나무', tier: '애벌레', dailyFocusTime: 4.0 },
  { id: 24, username: '희망이', tier: '번데기', dailyFocusTime: 5.4 },
  { id: 25, username: '미래왕', tier: '알', dailyFocusTime: 2.7 }
])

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
  const end = start + itemsPerPage
  return allRanking.value.slice(start, end)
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
</script>
