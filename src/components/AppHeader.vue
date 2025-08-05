<template>
  <header class="bg-white shadow-md border-b-2 border-orange-200">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between items-center h-16">
        <div class="flex items-center space-x-8">
          <div class="flex items-center space-x-3">
            <img 
              src="/images/nabang-logo.png" 
              alt="나방 로고" 
              class="w-10 h-10 object-contain"
            />
            <router-link to="/" class="text-2xl font-bold text-orange-600 hover:text-orange-700 transition-colors">
              나방
            </router-link>
          </div>
          <nav class="hidden md:flex space-x-6">
            <router-link 
              to="/study-room"
              class="text-gray-800 hover:text-orange-600 font-bold transition-colors whitespace-nowrap"
              :class="{ 'text-orange-600': currentPage === 'StudyRoom' }"
            >
              내 공부방
            </router-link>
            <router-link 
              to="/study"
              class="text-gray-800 hover:text-orange-600 font-bold transition-colors whitespace-nowrap"
              :class="{ 'text-orange-600': currentPage === 'Study' }"
            >
              스터디
            </router-link>
            <router-link 
              to="/ranking"
              class="text-gray-800 hover:text-orange-600 font-bold transition-colors whitespace-nowrap"
              :class="{ 'text-orange-600': currentPage === 'Ranking' }"
            >
              랭킹
            </router-link>
          </nav>
        </div>
        
        <!-- 고정 너비 우측 영역 - 스크롤바 보정 포함 -->
        <div class="min-w-[200px] flex justify-end">
          <div v-if="isLoggedIn" class="flex items-center space-x-3">
            <span class="text-gray-700 whitespace-nowrap">{{ user.nickname }}님</span>
            <button @click="$emit('logout')" class="text-orange-600 hover:text-orange-700 transition-colors whitespace-nowrap">
              로그아웃
            </button>
          </div>
          <router-link 
            v-else
            to="/login"
            class="bg-orange-500 hover:bg-orange-600 text-white px-6 py-2 rounded-full font-medium transition-colors whitespace-nowrap"
          >
            로그인
          </router-link>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue'

// 아래 코드 추가
const props = defineProps({
  currentPage: String,
  isLoggedIn: Boolean,
  user: Object
})

const emit = defineEmits(['logout'])
</script>

<style>
/* 전체 앱에 스크롤바 항상 표시 스타일을 추가합니다. */
html {
  overflow-y: scroll;
}

/* 활성 링크 스타일 - 로그인 버튼 제외 */
nav .router-link-active {
  color: #ea580c !important;
}

/* 로그인 버튼은 활성 링크 스타일 제외 */
.router-link-active.bg-orange-500 {
  color: white !important;
}
</style>
