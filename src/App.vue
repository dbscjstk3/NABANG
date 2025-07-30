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
import AppHeader from './components/AppHeader.vue'
import HomePage from './views/HomePage.vue'
import LoginPage from './views/LoginPage.vue'
import SignupPage from './views/SignupPage.vue'
import StudyRoomPage from './views/StudyRoomPage.vue'
import StudyPage from './views/StudyPage.vue'
import StudyVideoPage from './views/StudyVideoPage.vue'
import RankingPage from './views/RankingPage.vue'

const currentPage = ref('home')
const isLoggedIn = ref(false) // 기본값을 false로 변경
const currentStudy = ref(null)

const user = reactive({
  nickname: '나방이',
  tier: '번데기',
  exp: 750,
  maxExp: 1000,
  expPercent: 75
})

const handleNavigation = (page) => {
  // 로그인이 필요한 페이지들 체크
  const protectedPages = ['study-room', 'study', 'ranking']
  
  if (protectedPages.includes(page) && !isLoggedIn.value) {
    // 로그인이 필요한 페이지에 접근하려 할 때 로그인 페이지로 리다이렉트
    currentPage.value = 'login'
    return
  }
  
  currentPage.value = page
}

const handleLogin = (loginData) => {
  // 실제 로그인 로직은 나중에 백엔드와 연결
  console.log('로그인 시도:', loginData)
  isLoggedIn.value = true
  currentPage.value = 'study-room'
}

const handleSignup = (signupData) => {
  // 실제 회원가입 로직은 나중에 백엔드와 연결
  console.log('회원가입 시도:', signupData)
  user.nickname = signupData.nickname
  isLoggedIn.value = true
  currentPage.value = 'study-room'
}

const handleLogout = () => {
  isLoggedIn.value = false
  currentPage.value = 'home'
  console.log('로그아웃 완료')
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
