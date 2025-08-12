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

      <!-- 비어있을 때 -->
      <div v-else-if="!paginatedRanking.length" class="text-center py-10 text-gray-400">
        아직 랭킹 데이터가 없어요. 잠시 후 다시 시도해 주세요.
      </div>

      <!-- 표 -->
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
              :key="rank.key" 
              class="border-b border-gray-100 hover:bg-orange-50 transition-colors"
            >
              <!-- 등수 -->
              <td class="py-4 px-4">
                <div class="flex items-center">
                  <span v-if="getRealIndex(index) < 3" class="text-2xl mr-2">
                    {{ ['🥇', '🥈', '🥉'][getRealIndex(index)] }}
                  </span>
                  <span
                    class="font-bold text-lg"
                    :class="getRealIndex(index) < 3 ? 'text-orange-600' : 'text-gray-700'"
                  >
                    {{ getRealIndex(index) + 1 }}
                  </span>
                </div>
              </td>

              <!-- 닉네임 -->
              <td class="py-4 px-4">
                <span class="font-medium text-gray-800">{{ rank.nickname }}</span>
              </td>

              <!-- 티어 -->
              <td class="py-4 px-4">
                <div class="flex items-center space-x-2">
                  <span class="text-xl">{{ rank.tierEmoji }}</span>
                  <span class="font-medium text-gray-700">{{ rank.tierLabel }}</span>
                </div>
              </td>

              <!-- 일별 순공시간 -->
              <td class="py-4 px-4">
                <span class="font-bold text-purple-600">{{ rank.hours }}시간</span>
                <span class="ml-2 text-xs text-gray-400">({{ rank.minutes }}분)</span>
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
        {{ totalUsers ? currentPage : 0 }} / {{ totalUsers ? totalPages : 0 }} 페이지
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import ChallengeProgress from '../components/ChallengeProgress.vue'
import { fetchStudyTimeRanking } from '../services/ranking.js'

// 랭킹 데이터
const allRanking = ref([])
const loading = ref(false)

// 페이지네이션
const currentPage = ref(1)
const itemsPerPage = 10

// 티어 매핑 (백엔드 enum → 한글/이모지)
// ※ 현재 FastAPI 랭킹 응답에는 tier/nickname이 없으니, 프런트에서 임시 매핑/기본값 처리
const TIER_MAP = {
  EGG:         { label: '알',     emoji: '🥚' },
  CATERPILLAR: { label: '애벌레', emoji: '🐛' },
  BUTTERFLY:   { label: '나비',   emoji: '🦋' },
  MOTH:        { label: '나방',   emoji: '🪰' }, // 대체 이모지
  QUEEN:       { label: '퀸',     emoji: '👑' },
}
const mapTier = (t) => TIER_MAP[t] ?? { label: String(t ?? ''), emoji: '🥚' }
const minutesToHours = (m) => Math.round((Number(m || 0) / 60) * 10) / 10

// 분(minutes)을 받아서 시간 기준으로 티어를 결정하는 함수
const getTierByMinutes = (minutes) => {
  const hours = minutesToHours(minutes)
  
  if (hours >= 300) return TIER_MAP.MOTH.emoji        // 300시간 이상 → 나방
  if (hours >= 200) return TIER_MAP.BUTTERFLY.emoji   // 200시간 이상 → 나비  
  if (hours >= 100) return TIER_MAP.CATERPILLAR.emoji // 100시간 이상 → 애벌레
  return TIER_MAP.EGG.emoji                           // 그 외 → 알
}

// 랭킹 로드
async function loadRanking() {
  loading.value = true
  try {
    // fetchStudyTimeRanking는 "배열"을 반환하도록 구현되어 있음
    const res = await fetchStudyTimeRanking(1000)
    console.log('🔍 fetchStudyTimeRanking 응답(배열 예상):', res)

    const raw = Array.isArray(res)
      ? res
      : (Array.isArray(res?.data) ? res.data : (res?.data?.data ?? res?.data?.result ?? []))

    if (!Array.isArray(raw)) {
      console.warn('🔍 랭킹 raw가 배열이 아닙니다:', raw)
      allRanking.value = []
      return
    }

    // 내림차순 정렬(서버도 내림차순이지만 안전하게 한 번 더)
    raw.sort((a, b) =>
      (b?.pureStudyTime ?? b?.pure_study_time ?? b?.studyTime ?? b?.study_time ?? 0) -
      (a?.pureStudyTime ?? a?.pure_study_time ?? a?.studyTime ?? a?.study_time ?? 0)
    )

    // 기대 DTO: { device_id, pure_study_time } (FastAPI)
    allRanking.value = raw.map((item, idx) => {
      const minutes = Number(
        item?.pureStudyTime ?? item?.pure_study_time ?? item?.studyTime ?? item?.study_time ?? 0
      )
      const t = getTierByMinutes(minutes) // 없으면 기본값 처리
      const deviceId = item?.deviceId ?? item?.device_id
      return {
        key: deviceId ?? `${item?.nickname ?? '유저'}-${idx}`,
        nickname: item?.nickname ?? (deviceId ? String(deviceId) : '익명'),
        tierLabel: t.label,
        tierEmoji: t.emoji,
        minutes,
        hours: minutesToHours(minutes),
      }
    })


    console.log('🔍 최종 변환된 랭킹 데이터:', allRanking.value)
  } catch (e) {
    console.error('랭킹 조회 실패', e)
    allRanking.value = []
  } finally {
    loading.value = false
  }
}

// 계산 속성
const totalUsers = computed(() => allRanking.value.length)
const totalPages = computed(() => Math.ceil(totalUsers.value / itemsPerPage))
const startRank = computed(() => (totalUsers.value ? (currentPage.value - 1) * itemsPerPage + 1 : 0))
const endRank = computed(() => (totalUsers.value ? Math.min(currentPage.value * itemsPerPage, totalUsers.value) : 0))
const paginatedRanking = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  return allRanking.value.slice(start, start + itemsPerPage)
})
const visiblePages = computed(() => {
  if (!totalUsers.value) return []
  const pages = []
  const maxVisible = 5
  let start = Math.max(1, currentPage.value - Math.floor(maxVisible / 2))
  let end = Math.min(totalPages.value, start + maxVisible - 1)
  if (end - start + 1 < maxVisible) start = Math.max(1, end - maxVisible + 1)
  for (let i = start; i <= end; i++) pages.push(i)
  return pages
})

// 데이터 변화 시 페이지 리셋
watch(totalUsers, () => { currentPage.value = totalUsers.value ? 1 : 0 })

// 페이지네이션 함수
const goToPage = (page) => {
  if (!totalUsers.value) return
  if (page >= 1 && page <= totalPages.value) currentPage.value = page
}
const nextPage = () => {
  if (currentPage.value < totalPages.value) currentPage.value++
}
const previousPage = () => {
  if (currentPage.value > 1) currentPage.value--
}
const getRealIndex = (index) => (currentPage.value - 1) * itemsPerPage + index

// 데이터 변화 시 페이지 리셋
watch(totalUsers, () => { currentPage.value = totalUsers.value ? 1 : 0 })

// 자동 새로고침(선택): 60초마다
let timer
onMounted(() => {
  loadRanking()
  timer = setInterval(loadRanking, 60_000)
})
onBeforeUnmount(() => clearInterval(timer))
</script>
