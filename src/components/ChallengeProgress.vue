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
import api from '../services/api.js'

const items = ref([])        // ✅ 초기값 배열로
const loading = ref(false)
const error = ref('')

async function loadProgress() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.get('/challenges/progress')
    // ✅ 항상 배열로 정규화
    const list = Array.isArray(res.data)
      ? res.data
      : (Array.isArray(res.data?.data) ? res.data.data : [])
    // map 호출 전에 꼭 배열 보장
    items.value = list.map((it, idx) => ({
      id: it.challengeId ?? idx,
      title: it.title ?? '',
      requirement: it.requirements ?? it.requirement ?? 0,
      progress: it.progress ?? 0,
      completed: !!it.completed,
    }))
  } catch (e) {
    console.error('진행률 조회 실패', e)
    error.value = '진행률 조회 실패'
    items.value = []   // ✅ 실패 시에도 배열 유지
  } finally {
    loading.value = false
  }
}

onMounted(loadProgress)
</script>
