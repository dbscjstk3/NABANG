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
import { fetchProgress } from '../services/challenge.js' // ↓ 아래 3) 추가 파일

const challenges = ref([])   // ✅ 템플릿과 이름 일치
const loading = ref(false)

const ICONS = ['⏱️','🔥','🦾','💪','🚀','🌟'] // 순환사용

async function loadProgress() {
  loading.value = true
  try {
    // 항상 배열로 오도록 서비스에서 1차 정규화
    const list = await fetchProgress()

    challenges.value = list.map((it, idx) => {
      const id        = it.challenge_id ?? it.challengeId ?? idx + 1
      const title     = it.title ?? `챌린지 ${idx + 1}`
      const target    = it.requirements ?? it.requirement ?? it.target ?? 0
      const progress  = it.progress_minutes ?? it.progressMinutes ?? it.progress ?? 0
      const completed = Boolean(it.completed ?? it.isCompleted)

      return {
        id,
        title,
        target: Number(target) || 0,
        progress: Number(progress) || 0,
        completed,
        icon: ICONS[idx % ICONS.length],
        desc: `${Number(target) || 0}분 목표`,
      }
    })
  } catch (e) {
    console.error('진행률 조회 실패', e)
    challenges.value = []
  } finally {
    loading.value = false
  }
}

onMounted(loadProgress)
</script>
 