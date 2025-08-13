<template>
  <header class="bg-white sticky top-0 z-50">
    <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between items-center h-14">
        <div class="flex items-center space-x-6">
          <router-link to="/">
          <div class="flex items-center space-x-0">
            <img
              alt="나방 로고"
              class="w-9 h-9 object-contain filter hover:brightness-110 transition-all duration-300"
              style="filter: brightness(0) saturate(100%) invert(27%) sepia(51%) saturate(2878%) hue-rotate(250deg) brightness(104%) contrast(97%);"
              src="/images/nabang-logo.png"
            />
            <div class="text-xl font-bold text-purple-500">
              나방
            </div>
          </div>
          </router-link>

          <!-- Desktop Navigation -->
          <nav class="hidden lg:flex space-x-14 absolute left-1/2 transform -translate-x-1/2">
            <router-link
              :class="{ 'text-black font-semibold': currentPage === 'StudyRoom' }"
              class="text-gray-700 hover:text-purple-800 font-medium transition-colors whitespace-nowrap text-md"
              to="/study-room"
            >
              내 공부방
            </router-link>
            <router-link
              :class="{ 'text-black font-semibold': currentPage === 'Study' }"
              class="text-gray-700 hover:text-purple-800 font-medium transition-colors whitespace-nowrap text-md"
              to="/study"
            >
              스터디
            </router-link>
            <router-link
              :class="{ 'text-black font-semibold': currentPage === 'Ranking' }"
              class="text-gray-700 hover:text-purple-800 font-medium transition-colors whitespace-nowrap text-md"
              to="/ranking"
            >
              랭킹
            </router-link>
          </nav>
        </div>

        <!-- Right side -->
        <div class="flex items-center space-x-3">
          <!-- Mobile User info or Login (visible on mobile only) -->
          <div class="sm:hidden flex items-center">
            <div v-if="isLoggedIn" class="flex items-center space-x-2">
              <span class="text-gray-700 text-sm font-medium">{{ user.nickname }}</span>
              <button class="text-orange-500 hover:text-purple-800 transition-colors text-sm font-medium" @click="$emit('logout')">
                로그아웃
              </button>
            </div>
            <router-link
              v-else
              class="bg-orange-500 hover:text-purple-800 text-white px-4 py-1.5 rounded-full font-medium transition-colors text-sm shadow-md hover:shadow-lg"
              to="/login"
            >
              로그인
            </router-link>
          </div>

          <!-- Desktop User info or Login (hidden on mobile) -->
          <div class="hidden sm:flex items-center min-w-[180px] justify-end">
            <div v-if="isLoggedIn" class="flex items-center space-x-3">
              <span class="text-gray-700 whitespace-nowrap text-sm font-medium">{{ user.nickname }}님</span>
              <button class="text-orange-500 hover:text-purple-800 transition-colors whitespace-nowrap text-sm font-medium" @click="$emit('logout')">
                로그아웃
              </button>
            </div>
            <router-link
              v-else
              class="text-gray-700 hover:text-purple-800 font-medium transition-colors whitespace-nowrap text-md"
              to="/login"
            >
              로그인
            </router-link>
          </div>

          <!-- Mobile menu button -->
          <button
            class="lg:hidden p-2 rounded-md text-gray-700 hover:text-orange-500 hover:bg-gray-100 transition-colors"
            @click="toggleMobileMenu"
          >
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path v-if="!showMobileMenu" d="M4 6h16M4 12h16M4 18h16" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" />
              <path v-else d="M6 18L18 6M6 6l12 12" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" />
            </svg>
          </button>
        </div>
      </div>

      <!-- Mobile Navigation -->
      <div v-if="showMobileMenu" class="lg:hidden border-t border-gray-200 py-4">
        <nav class="flex flex-col space-y-3">
          <router-link
            :class="{ 'text-orange-500 font-semibold bg-orange-50': currentPage === 'StudyRoom' }"
            class="text-gray-700 hover:text-orange-500 font-medium transition-colors px-4 py-2 rounded-lg hover:bg-gray-50"
            to="/study-room"
            @click="closeMobileMenu"
          >
            내 공부방
          </router-link>
          <router-link
            :class="{ 'text-orange-500 font-semibold bg-orange-50': currentPage === 'Study' }"
            class="text-gray-700 hover:text-orange-500 font-medium transition-colors px-4 py-2 rounded-lg hover:bg-gray-50"
            to="/study"
            @click="closeMobileMenu"
          >
            스터디
          </router-link>
          <router-link
            :class="{ 'text-orange-500 font-semibold bg-orange-50': currentPage === 'Ranking' }"
            class="text-gray-700 hover:text-orange-500 font-medium transition-colors px-4 py-2 rounded-lg hover:bg-gray-50"
            to="/ranking"
            @click="closeMobileMenu"
          >
            랭킹
          </router-link>

          <!-- Mobile User Section (원래대로 복구) -->
          <div class="border-t border-gray-200 pt-3 mt-3">
            <div v-if="isLoggedIn" class="flex flex-col space-y-2 px-4">
              <span class="text-gray-700 font-medium">{{ user.nickname }}님</span>
              <button class="text-orange-500 hover:text-orange-600 transition-colors font-medium text-left" @click="$emit('logout'); closeMobileMenu()">
                로그아웃
              </button>
            </div>
            <router-link
              v-else
              class="block mx-4 bg-orange-500 hover:bg-orange-600 text-white px-5 py-2 rounded-full font-medium transition-colors text-center shadow-md hover:shadow-lg"
              to="/login"
              @click="closeMobileMenu"
            >
              로그인
            </router-link>
          </div>
        </nav>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, watchEffect } from 'vue'

const props = defineProps({
  currentPage: String,
  isLoggedIn: Boolean,
  user: Object
})

// props 변경 감지
watchEffect(() => {
  console.log('🔍 AppHeader props:', {
    currentPage: props.currentPage,
    isLoggedIn: props.isLoggedIn,
    user: props.user,
    userNickname: props.user?.nickname
  })
})

const emit = defineEmits(['logout'])

const showMobileMenu = ref(false)

const toggleMobileMenu = () => {
  showMobileMenu.value = !showMobileMenu.value
}

const closeMobileMenu = () => {
  showMobileMenu.value = false
}
</script>
