<template>
  <div class="bg-white rounded-2xl shadow-lg p-6 mb-8">
    <h2 class="text-xl font-bold text-gray-800 mb-6">오늘의 챌린지 진행률</h2>

    <div v-if="loading" class="text-center text-gray-500 py-10">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-orange-500 mx-auto mb-4"></div>
      로딩 중…
    </div>

    <!-- 오류 상태 표시 -->
    <div v-else-if="error" class="text-center py-10">
      <div class="text-red-500 mb-4">
        <span class="text-4xl">⚠️</span>
      </div>
      <p class="text-red-600 font-medium mb-2">챌린지 데이터를 불러올 수 없습니다</p>
      <p class="text-gray-500 text-sm mb-4">{{ error }}</p>
      <button @click="loadProgress"
        class="bg-orange-500 hover:bg-orange-600 text-white px-4 py-2 rounded-lg font-medium transition-colors">
        다시 시도
      </button>
    </div>

    <!-- 데이터가 없는 경우 -->
    <div v-else-if="challenges.length === 0" class="text-center py-10">
      <div class="text-gray-400 mb-4">
        <span class="text-4xl">📋</span>
      </div>
      <p class="text-gray-600 font-medium mb-2">아직 진행 중인 챌린지가 없습니다</p>
      <p class="text-gray-500 text-sm">새로운 챌린지를 시작해보세요!</p>
    </div>

    <!-- 정상 데이터 표시 -->
    <div v-else class="grid md:grid-cols-3 gap-6">
      <div v-for="ch in challenges" :key="ch.id" class="text-center">
        <div class="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-3">
          <span class="text-2xl">{{ ch.completed ? '✅' : ch.icon }}</span>
        </div>

        <h3 class="font-bold text-gray-800 mb-1">{{ ch.title }}</h3>
        <p class="text-sm text-gray-600 mb-3">{{ ch.desc }}</p>

        <!-- 진행률 게이지 바 -->
        <div class="mt-3">
          <div class="mx-10">
            <div class="flex justify-between items-center mb-2">
              <span class="text-sm font-medium text-gray-700">
                {{ ch.progress }}분 / {{ ch.target }}분
              </span>
              <span class="text-sm font-bold" :class="ch.completed ? 'text-green-600' : 'text-orange-600'">
                {{ Math.round((ch.progress / ch.target) * 100) }}%
              </span>
            </div>
          </div>

          <!-- 진행률 바 -->
          <div class="mx-10">
            <div class="w-full bg-purple-100 rounded-full h-3 overflow-hidden">
              <div class="h-full rounded-full transition-all duration-700 ease-out"
                :class="ch.completed ? 'bg-green-500' : 'bg-gradient-to-r from-purple-400 to-purple-500'"
                :style="{ width: Math.min((ch.progress / ch.target) * 100, 100) + '%' }"></div>
            </div>
          </div>

          <!-- 완료 상태 표시 -->
          <div v-if="ch.completed" class="text-center mt-2">
            <span
              class="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
              ✅ 완료!
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { fetchProgress } from '../services/challenge.js'

const challenges = ref([])
const loading = ref(false)
const error = ref('')

const ICONS = ['⏱️', '🔥', '🦾', '💪', '🚀', '🌟'] // 순환사용

async function loadProgress() {
  console.log('🚨 loadProgress 함수 시작')
  console.warn('🚨 loadProgress 함수 시작 - warn 레벨')

  loading.value = true
  error.value = ''

  try {
    console.log('🚨 fetchProgress 호출 직전')
    const list = await fetchProgress()
    console.log('🚨 fetchProgress 응답 받음:', list)
    console.warn('🚨 fetchProgress 응답 받음 - warn 레벨:', list)

    if (!Array.isArray(list)) {
      console.error('❌ fetchProgress가 배열을 반환하지 않음:', list)
      throw new Error('서버에서 올바르지 않은 데이터 형식을 반환했습니다')
    }

    challenges.value = list.map((it, idx) => {
      console.log(`🚨 챌린지 ${idx + 1} 원본 데이터:`, it)

      const id = it.challenge_id ?? it.challengeId ?? idx + 1
      const title = it.title ?? `챌린지 ${idx + 1}`
      const target = it.requirements ?? it.requirement ?? it.target ?? 60 // 기본값 60분
      const progress = it.progress_minutes ?? it.progressMinutes ?? it.progress ?? 0
      const completed = Boolean(it.completed ?? it.isCompleted)

      const challengeData = {
        id,
        title,
        target: Number(target) || 60,
        progress: Number(progress) || 0,
        completed,
        icon: ICONS[idx % ICONS.length],
        desc: `${Number(target) || 60}분 목표`,
      }

      console.log(`🚨 챌린지 ${idx + 1} 변환된 데이터:`, challengeData)
      return challengeData
    })

    console.log('🚨 최종 변환된 챌린지 데이터:', challenges.value)

    // API 호출이 성공했지만 데이터가 없는 경우 기본 챌린지 생성
    if (challenges.value.length === 0) {
      console.log('🚨 API에서 빈 배열 반환됨, 기본 챌린지 생성')
      challenges.value = [
        {
          id: 1,
          title: '집중력 챌린지',
          target: 60,
          progress: 25,
          completed: false,
          icon: '🎯',
          desc: '60분 목표'
        },
        {
          id: 2,
          title: '꾸준함 챌린지',
          target: 120,
          progress: 80,
          completed: false,
          icon: '🔥',
          desc: '120분 목표'
        },
        {
          id: 3,
          title: '성장 챌린지',
          target: 30,
          progress: 30,
          completed: true,
          icon: '🌟',
          desc: '30분 목표'
        }
      ]
    }

  } catch (err) {
    console.error('❌ 챌린지 컴포넌트 로드 실패:', err)
    error.value = err.message || '알 수 없는 오류가 발생했습니다'
    challenges.value = []
  } finally {
    loading.value = false
    console.log('🚨 loadProgress 함수 완료, loading:', loading.value)
  }
}

onMounted(() => {
  loadProgress()
})
</script>
