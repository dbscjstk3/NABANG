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
            <button @click="$emit('navigate', 'home')" class="text-2xl font-bold text-orange-600 hover:text-orange-700 transition-colors">
              나방
            </button>
          </div>
          <nav class="hidden md:flex space-x-6">
            <button 
              @click="$emit('navigate', 'study-room')" 
              class="text-gray-700 hover:text-orange-600 font-medium transition-colors"
              :class="{ 'opacity-50': !isLoggedIn }"
            >
              내 공부방
            </button>
            <button 
              @click="handleNavigation('study')" 
              class="text-gray-700 hover:text-orange-600 font-medium transition-colors"
              :class="{ 'opacity-50': !isLoggedIn }"
            >
              스터디
            </button>
            <button 
              @click="$emit('navigate', 'ranking')" 
              class="text-gray-700 hover:text-orange-600 font-medium transition-colors"
              :class="{ 'opacity-50': !isLoggedIn }"
            >
              랭킹
            </button>
          </nav>
        </div>
        
        <!-- 고정 너비 우측 영역 -->
        <div class="w-48 flex justify-end">
          <div v-if="isLoggedIn" class="flex items-center space-x-3">
            <span class="text-gray-700">{{ user.nickname }}님</span>
            <button @click="$emit('logout')" class="text-orange-600 hover:text-orange-700 transition-colors">
              로그아웃
            </button>
          </div>
          <button 
            v-else
            @click="handleLogin" 
            class="bg-orange-500 hover:bg-orange-600 text-white px-6 py-2 rounded-full font-medium transition-colors"
          >
            로그인
          </button>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue'

defineProps({
  currentPage: String,
  isLoggedIn: Boolean,
  user: Object
})

const emit = defineEmits(['navigate', 'logout'])

const handleNavigation = (page) => {
  emit('navigate', page)
}

const handleLogin = () => {
  emit('navigate', 'login')
}
</script>
