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
const isLoggedIn = ref(false) // 기본적으로 로그아웃 상태

const user = reactive({
  nickname: localStorage.getItem('userNickname'),
  userId: localStorage.getItem('userId'), // 문자열로 그대로 사용
  email: localStorage.getItem('userEmail'),
  role: localStorage.getItem('userRole'),
  tier: localStorage.getItem('userTier') ?? 'BRONZE',
  exp: parseInt(localStorage.getItem('userExp')) || 0 // 경험치만 숫자로 파싱
})

console.log('🔍 초기 사용자 정보:', user.nickname)
console.log('🔍 localStorage userNickname:', localStorage.getItem('userNickname'))
console.log('🔍 localStorage user:', localStorage.getItem('user'))
console.log('🔍 isLoggedIn:', isLoggedIn.value)

// 로그인 상태를 localStorage에서 불러오기
onMounted(() => {
  const savedLoginState = localStorage.getItem('isLoggedIn')
  const accessToken = localStorage.getItem('accessToken')
  const userNickname = localStorage.getItem('userNickname')

  console.log('🔍 onMounted 체크:', {
    savedLoginState,
    accessToken: !!accessToken,
    userNickname
  })

  // 토큰과 로그인 상태가 모두 있을 때만 로그인 상태로 설정
  if (savedLoginState === 'true' && accessToken) {
    isLoggedIn.value = true

    // localStorage에서 사용자 정보 개별 로드
    if (userNickname) {
      user.nickname = userNickname
      user.userId = localStorage.getItem('userId') // 문자열로 그대로 사용
      user.email = localStorage.getItem('userEmail')
      user.role = localStorage.getItem('userRole')
      user.tier = localStorage.getItem('userTier') || 'BRONZE'
      user.exp = localStorage.getItem('userExp') ? parseInt(localStorage.getItem('userExp')) : 0
    }

    console.log('🔍 로그인 상태 복원 완료:', user.nickname)
  } else {
    // 토큰이 없거나 로그인 상태가 아니면 로그아웃 처리
    isLoggedIn.value = false
    console.log('🔍 로그인 상태가 없어서 로그아웃 상태로 설정')
  }

  console.log('🔍 onMounted 후 로그인 상태:', isLoggedIn.value)
  console.log('🔍 onMounted 후 user.nickname:', user.nickname)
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

// user 객체 변경 감지
watch(user, (newUser) => {
  console.log('🔍 user 객체 변경됨:', newUser)
  console.log('🔍 새로운 닉네임:', newUser.nickname)
}, { deep: true })

const handleLogin = (loginData) => {
  console.log('🔍 로그인 시도:', loginData)
  console.log('🔍 받은 닉네임:', loginData.nickname)
  console.log('🔍 받은 사용자 ID:', loginData.userId)
  console.log('🔍 받은 역할:', loginData.role)
  console.log('🔍 받은 티어:', loginData.tier)
  console.log('🔍 받은 경험치:', loginData.exp)

  // 사용자 정보 업데이트
  user.nickname = loginData.nickname
  user.userId = loginData.userId
  user.email = loginData.email
  user.role = loginData.role
  user.tier = loginData.tier
  user.exp = loginData.exp || 0
  user.maxExp = loginData.maxExp || 1000

  // localStorage에 사용자 정보 저장
  localStorage.setItem('userNickname', loginData.nickname)
  localStorage.setItem('userId', loginData.userId)
  localStorage.setItem('userEmail', loginData.email)
  localStorage.setItem('userRole', loginData.role)
  localStorage.setItem('userTier', loginData.tier)
  localStorage.setItem('userExp', loginData.exp)
  localStorage.setItem('userMaxExp', loginData.maxExp || 1000)
  localStorage.setItem('user', JSON.stringify(user))

  console.log('🔍 업데이트 후 user.nickname:', user.nickname)
  console.log('🔍 업데이트 후 user.exp:', user.exp)
  console.log('🔍 업데이트 후 user.maxExp:', user.maxExp)
  console.log('🔍 저장된 localStorage:', localStorage.getItem('userNickname'))

  isLoggedIn.value = true
  router.push('/study-room')
}

const handleSignup = (signupData) => {
  console.log('회원가입 시도:', signupData)

  // localStorage에서 실제 저장된 사용자 정보를 가져와서 사용
  const storedNickname = localStorage.getItem('userNickname')
  const storedTier = localStorage.getItem('userTier')
  const storedUserId = localStorage.getItem('userId')
  const storedEmail = localStorage.getItem('userEmail')
  const storedRole = localStorage.getItem('userRole')
  const storedExp = localStorage.getItem('userExp')

  console.log('🔍 회원가입 완료 - 저장된 정보 확인:')
  console.log('🔍 저장된 닉네임:', storedNickname)
  console.log('🔍 저장된 티어:', storedTier)
  console.log('🔍 저장된 사용자ID:', storedUserId)

  // localStorage에 저장된 정보가 있으면 그것을 사용, 없으면 폼 데이터 사용
  user.nickname = storedNickname || signupData.nickname
  user.userId = storedUserId || null // 문자열로 그대로 사용
  user.email = storedEmail || signupData.email
  user.role = storedRole || 'USER'
  user.tier = storedTier || 'BRONZE'
  user.exp = storedExp ? parseInt(storedExp) : 0

  console.log('🔍 최종 설정된 사용자 정보:')
  console.log('🔍 닉네임:', user.nickname)
  console.log('🔍 티어:', user.tier)
  console.log('🔍 경험치:', user.exp)
  console.log('🔍 사용자ID (문자열):', user.userId)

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
    
    // 사용자 객체 초기화
    Object.assign(user, {
      nickname: null,
      userId: null,
      email: null,
      role: null,
      tier: '번데기',
      exp: 0,
      maxExp: 1000,
      expPercent: 75
    })
    
    // localStorage는 AuthService에서 이미 정리했으므로 중복 제거
    // localStorage.removeItem('isLoggedIn')
    // localStorage.removeItem('user')
    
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
