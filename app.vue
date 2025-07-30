<template>
  <div class="min-h-screen bg-gradient-to-br from-orange-50 to-purple-50">
    <AppHeader 
      :current-page="currentPage" 
      :is-logged-in="isLoggedIn"
      :user="user"
      @navigate="handleNavigation"
      @logout="handleLogout"
    />
    
    <main class="flex-1">
      <HomePage v-if="currentPage === 'home'" @navigate="handleNavigation" />
      <LoginPage v-if="currentPage === 'login'" @login="handleLogin" @navigate="handleNavigation" />
      <SignupPage v-if="currentPage === 'signup'" @signup="handleSignup" @navigate="handleNavigation" />
      <StudyRoomPage v-if="currentPage === 'study-room'" :user="user" />
      <StudyPage v-if="currentPage === 'study'" :user="user" @navigate="handleNavigation" @join-study="joinStudy" />
      <StudyVideoPage v-if="currentPage === 'study-video'" :study-info="currentStudy" @navigate="handleNavigation" />
      <RankingPage v-if="currentPage === 'ranking'" />
    </main>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import AppHeader from '@/components/AppHeader.vue'
import HomePage from '@/views/HomePage.vue'
import LoginPage from '@/views/LoginPage.vue'
import SignupPage from '@/views/SignupPage.vue'
import StudyRoomPage from '@/views/StudyRoomPage.vue'
import StudyPage from '@/views/StudyPage.vue'
import StudyVideoPage from '@/views/StudyVideoPage.vue'
import RankingPage from '@/views/RankingPage.vue'

const currentPage = ref('home')
const isLoggedIn = ref(true) // 로그인 상태 유지
const currentStudy = ref(null)

const user = reactive({
  nickname: '나방이',
  tier: '번데기',
  exp: 750,
  maxExp: 1000,
  expPercent: 75
})

const handleNavigation = (page) => {
  currentPage.value = page
}

const handleLogin = (loginData) => {
  isLoggedIn.value = true
  currentPage.value = 'study-room'
}

const handleSignup = (signupData) => {
  user.nickname = signupData.nickname
  isLoggedIn.value = true
  currentPage.value = 'study-room'
}

const handleLogout = () => {
  isLoggedIn.value = false
  currentPage.value = 'home'
}

const joinStudy = (study) => {
  currentStudy.value = study
  currentPage.value = 'study-video'
}
</script>

<style scoped>
/* Custom scrollbar for better UX */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb {
  background: #fb923c;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #ea580c;
}
</style>
