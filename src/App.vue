<template>
  <div class="min-h-screen bg-gradient-to-br from-orange-50 to-purple-50">
    <AppHeader 
      :current-page="$route.name"
      :is-logged-in="isLoggedIn"
      :user="user"
      @logout="handleLogout"
    />
    
    <main class="flex-1">
      <router-view 
        :user="user"
        @login="handleLogin"
        @signup="handleSignup"
        @join-study="joinStudy"
      />
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from './components/AppHeader.vue'
import { authService } from './services/authService.js'

const router = useRouter()
const isLoggedIn = ref(true) // 임시로 로그인 상태로 설정

const user = reactive({
  nickname: '나방이',
  tier: '번데기',
  exp: 750,
  maxExp: 1000,
  expPercent: 75
})

// 로그인 상태를 localStorage에서 불러오기 (임시로 비활성화)
onMounted(() => {
  // 임시로 인증 가드 비활성화 (개발 편의를 위해)
  // TODO: 실제 서비스 배포 시에는 아래 주석을 해제하고 활성화
  /*
  const savedLoginState = localStorage.getItem('isLoggedIn')
  if (savedLoginState === 'true') {
    isLoggedIn.value = true
    
    // 저장된 사용자 정보 불러오기
    const savedUser = localStorage.getItem('user')
    if (savedUser) {
      Object.assign(user, JSON.parse(savedUser))
    }
  }
  */
  
  // 임시: 기본 사용자 정보 설정
  console.log('🔧 개발 모드: 로그인 없이 모든 페이지 접근 가능')
})

// 로그인 상태 변경 시 localStorage에 저장
watch(isLoggedIn, (newValue) => {
  localStorage.setItem('isLoggedIn', newValue.toString())
  if (newValue) {
    localStorage.setItem('user', JSON.stringify(user))
  } else {
    localStorage.removeItem('user')
  }
})

const handleLogin = (loginData) => {
  console.log('로그인 시도:', loginData)
  isLoggedIn.value = true
  router.push('/study-room')
}

const handleSignup = (signupData) => {
  console.log('회원가입 시도:', signupData)
  user.nickname = signupData.nickname
  isLoggedIn.value = true
  router.push('/study-room')
}

const handleLogout = async () => {
  try {
    // 백엔드에 로그아웃 요청
    await authService.logout()
    console.log('로그아웃 완료')
  } catch (error) {
    console.error('로그아웃 에러:', error)
  } finally {
    // 로컬 상태 정리
    isLoggedIn.value = false
    localStorage.removeItem('isLoggedIn')
    localStorage.removeItem('user')
    router.push('/')
  }
}

const joinStudy = (study) => {
  router.push(`/study/${study.id}`)
}
</script>

<style scoped>
/* 스크롤바 항상 표시로 레이아웃 시프트 방지 */
:global(html) {
  overflow-y: scroll;
}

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
