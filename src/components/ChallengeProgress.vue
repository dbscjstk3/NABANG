<!-- src/components/ChallengeProgress.vue -->
<template>
  <div class="bg-white rounded-2xl shadow-lg p-6 mb-8">
    <h2 class="text-2xl font-bold text-gray-800 mb-6">🎯 오늘의 챌린지 진행률</h2>
    <div v-if="loading" class="text-center text-gray-500 py-10">로딩 중…</div>
    <div v-else class="grid md:grid-cols-3 gap-6">
      <div
        v-for="ch in challenges"
        :key="ch.id"
        class="text-center"
      >
        <div
          class="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-3"
          :class="ch.completed ? 'bg-green-100' : 'bg-orange-100'"
        >
          <span class="text-2xl">
            {{ ch.completed ? '✅' : icons[ch.id] }}
          </span>
        </div>
        <h3 class="font-bold text-gray-800 mb-2">{{ ch.title }}</h3>
        <p class="text-sm text-gray-600 mb-4">{{ descriptions[ch.id] }}</p>
        <div class="mt-2">
          <span
            class="text-sm font-medium"
            :class="ch.completed ? 'text-green-600' : 'text-orange-600'"
          >
            {{ ch.completed
                ? '완료!'
                : `${ch.progress}${ ch.id === 2 ? '%' : '분' } / ${ch.target}${ ch.id === 2 ? '%' : '분' }`
            }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import {fetchProgress, fetchCompletedChallenges } from "../services/challenges"

// ① API 로 부터 받아온 챌린지 진행률 리스트
const challenges = ref([])
const loading    = ref(false)

// ② id별 아이콘·설명 매핑
//    id 값은 BE에서 내려주는 challengeId 를 가정합니다.
const icons = {
  1: '⏰', // 일일 공부시간
  2: '🧠', // 일일 집중도
  3: '🎯'  // 일일 목표 달성
}
const descriptions = {
  1: '하루에 1시간 이상 공부하기',
  2: '집중도 70% 이상 달성하기',
  3: '설정한 목표 시간 달성하기'
}

// ③ 로드 함수
async function loadProgress() {
  loading.value = true
  try {
    const res = await fetchProgress('/challenges/progress')  
    // res.data: [{ challengeId, title, requirements, progress, … }, …]
    challenges.value = res.data.map(c => ({
      id:          c.challengeId,
      title:       c.title,
      target:      c.requirements,
      progress:    c.progress,
      completed:   c.progress >= c.requirements
    }))
  } catch (e) {
    console.error('진행률 조회 실패', e)
  } finally {
    loading.value = false
  }
}

onMounted(loadProgress)
</script>

<style scoped>
</style>
