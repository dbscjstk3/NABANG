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
      <h2 class="text-2xl font-bold text-gray-800 mb-6">⚡ 실시간 랭킹</h2>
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
            <tr v-for="(rank, index) in ranking" :key="rank.id" class="border-b border-gray-100 hover:bg-orange-50 transition-colors">
              <td class="py-4 px-4">
                <div class="flex items-center">
                  <span v-if="index < 3" class="text-2xl mr-2">{{ ['🥇', '🥈', '🥉'][index] }}</span>
                  <span class="font-bold text-lg" :class="index < 3 ? 'text-orange-600' : 'text-gray-700'">
                    {{ index + 1 }}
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
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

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

const ranking = ref([
  { id: 1, username: '공부신', tier: '팅커벨', dailyFocusTime: 8.5 },
  { id: 2, username: '집중왕', tier: '나방', dailyFocusTime: 7.2 },
  { id: 3, username: '열공러', tier: '나방', dailyFocusTime: 6.8 },
  { id: 4, username: '스터디킹', tier: '번데기', dailyFocusTime: 6.1 },
  { id: 5, username: '공부벌레', tier: '번데기', dailyFocusTime: 5.9 },
  { id: 6, username: '나방이', tier: '번데기', dailyFocusTime: 4.5 },
  { id: 7, username: '애벌레짱', tier: '애벌레', dailyFocusTime: 4.2 },
  { id: 8, username: '새싹이', tier: '애벌레', dailyFocusTime: 3.8 },
  { id: 9, username: '초보자', tier: '알', dailyFocusTime: 2.1 },
  { id: 10, username: '시작이', tier: '알', dailyFocusTime: 1.5 }
])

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
