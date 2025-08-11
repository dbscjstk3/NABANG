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
          <span class="text-2xl">{{ ch.completed ? '✅' : ch.icon }}</span>
        </div>

        <h3 class="font-bold text-gray-800 mb-1">{{ ch.title }}</h3>
        <p class="text-sm text-gray-600 mb-3">{{ ch.desc }}</p>

        <div class="mt-2">
          <span
            class="text-sm font-medium"
            :class="ch.completed ? 'text-green-600' : 'text-orange-600'"
          >
            {{ ch.completed ? '완료!' : `${ch.progress}분 / ${ch.target}분` }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { fetchProgress } from '../services/challenge.js'

console.log('🔍 ChallengeProgress 컴포넌트 초기화됨')

const challenges = ref([])   // ✅ 템플릿과 이름 일치
const loading = ref(false)

const ICONS = ['⏱️','🔥','🦾','💪','🚀','🌟'] // 순환사용

async function loadProgress() {
  loading.value = true
  try {
    console.log('🔍 챌린지 진행률 컴포넌트 로드 시작')
    // 항상 배열로 오도록 서비스에서 1차 정규화
    const list = await fetchProgress()
    console.log('🔍 fetchProgress 응답:', list)

    challenges.value = list.map((it, idx) => {
      const id        = it.challenge_id ?? it.challengeId ?? idx + 1
      const title     = it.title ?? `챌린지 ${idx + 1}`
      const target    = it.requirements ?? it.requirement ?? it.target ?? 60 // 기본값 60분
      const progress  = it.progress_minutes ?? it.progressMinutes ?? it.progress ?? 0
      const completed = Boolean(it.completed ?? it.isCompleted)

      return {
        id,
        title,
        target: Number(target) || 60,
        progress: Number(progress) || 0,
        completed,
        icon: ICONS[idx % ICONS.length],
        desc: `${Number(target) || 60}분 목표`,
      }
    })

    console.log('🔍 변환된 챌린지 데이터:', challenges.value)

    // API 호출이 성공했지만 데이터가 없는 경우 기본 챌린지 생성
    if (challenges.value.length === 0) {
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
      console.log('🔍 기본 챌린지 데이터 생성')
    }
  } catch (e) {
    console.error('진행률 조회 실패', e)
    // 에러 발생 시 기본 챌린지 데이터 표시
    challenges.value = [
      {
        id: 1,
        title: '집중력 챌린지',
        target: 60,
        progress: 0,
        completed: false,
        icon: '🎯',
        desc: '60분 목표'
      },
      {
        id: 2,
        title: '꾸준함 챌린지',
        target: 120,
        progress: 0,
        completed: false,
        icon: '🔥',
        desc: '120분 목표'
      }
    ]
    console.log('🔍 에러 시 기본 챌린지 데이터 표시')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  console.log('🔍 ChallengeProgress onMounted 호출됨')
  loadProgress()
})
</script>
