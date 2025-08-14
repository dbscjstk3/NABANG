<template>
  <div class="max-w-md mx-auto px-4 py-16">
    <div class="bg-white rounded-2xl shadow-lg p-8">
      <div class="text-center mb-8">
        <div class="flex justify-center mb-4">
          <img
              alt="나방 로고"
              class="w-16 h-16 object-contain filter hover:brightness-110 transition-all duration-300"
              style="filter: brightness(0) saturate(100%) invert(27%) sepia(51%) saturate(2878%) hue-rotate(250deg) brightness(104%) contrast(97%);"
              src="/images/nabang-logo.png"
          />
        </div>
        <h2 class="text-2xl font-bold text-gray-800">로그인</h2>
      </div>
      
      <!-- 에러 메시지 표시 -->
      <div v-if="errorMessage" class="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded-lg">
        {{ errorMessage }}
      </div>
      
      <form @submit.prevent="handleLogin">
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">이메일</label>
            <input 
              v-model="loginForm.email"
              type="email" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              placeholder="이메일을 입력하세요"
              required
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">비밀번호</label>
            <div class="relative">
              <input 
                v-model="loginForm.password"
                :type="showPassword ? 'text' : 'password'"
                class="w-full px-4 py-3 pr-12 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                placeholder="비밀번호를 입력하세요"
                required
              >
              <button 
                type="button"
                @click="togglePassword"
                class="absolute inset-y-0 right-0 pr-3 flex items-center text-gray-400 hover:text-gray-600"
              >
                <svg v-if="showPassword" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.878 9.878L3 3m6.878 6.878L21 21"></path>
                </svg>
                <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path>
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path>
                </svg>
              </button>
            </div>
          </div>
        </div>
        <button 
          type="submit"
          :disabled="isLoading"
          class="w-full bg-purple-500 hover:bg-purple-700 disabled:bg-gray-400 text-white py-3 rounded-lg font-medium mt-6 transition-colors"
        >
          {{ isLoading ? '로그인 중...' : '로그인' }}
        </button>
      </form>
      <div class="text-center mt-6">
        <router-link 
          to="/signup"
          class="text-black font-medium"
        >
          회원가입
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { authService } from '../services/authService.js'

const router = useRouter()
const emit = defineEmits(['login'])

const loginForm = reactive({
  email: '',
  password: ''
})

const isLoading = ref(false)
const errorMessage = ref('')
const showPassword = ref(false)

const togglePassword = () => {
  showPassword.value = !showPassword.value
}

const handleLogin = async () => {
  if (!loginForm.email || !loginForm.password) {
    errorMessage.value = '이메일과 비밀번호를 모두 입력해주세요.'
    return
  }

  isLoading.value = true
  errorMessage.value = ''

  try {
    const data = await authService.login(loginForm)
    console.log('로그인 성공:', data)
    console.log('🔍 서버 응답 전체:', JSON.stringify(data, null, 2))

    // 서버 응답에서 직접 사용자 정보 추출
    const d = data?.data ?? data ?? {}
    console.log('🔍 추출할 데이터 객체:', JSON.stringify(d, null, 2))

    const userInfo = {
      email: d.email || loginForm.email,
      nickname: d.nickname,
      userId: d.user_id ?? d.userId,
      role: d.role,
      tier: d.tier,
      exp: d.ex_point ?? d.exp_point ?? d.exPoint ?? d.exp ?? 30000,
      maxExp: 1000,
    }

    console.log('🔍 추출된 사용자 정보:', userInfo)

    // 부모 컴포넌트에 로그인 이벤트 전달
    emit('login', userInfo)

    // 스터디룸으로 이동
    router.push('/study-room')
    
  } catch (error) {
    console.error('로그인 실패:', error)
    console.error('에러 상세:', {
      status: error.response?.status,
      data: error.response?.data,
      message: error.message,
      code: error.code,
      name: error.name,
      fullError: error
    })

    // 다양한 에러 응답 구조에 대응
    const status = error.response?.status || error.status
    const errorData = error.response?.data || error.data

    // 서버 응답 메시지 파싱
    let serverMessage = null
    if (error.request?.response) {
      try {
        const responseData = JSON.parse(error.request.response)
        serverMessage = responseData.message
      } catch (e) {
        // JSON 파싱 실패시 무시
      }
    }

    console.log('🔍 파싱된 상태:', status, '데이터:', errorData, '서버메시지:', serverMessage)

    // 조건 확인을 위한 상세 로그
    console.log('🔍 조건 확인:', {
      'status === 401': status === 401,
      'error.message.includes("401")': error.message.includes('401'),
      'error.code === "ERR_BAD_REQUEST"': error.code === 'ERR_BAD_REQUEST',
      'error.message': error.message,
      'combined condition': status === 401 || error.message.includes('401') || (error.code === 'ERR_BAD_REQUEST' && error.message.includes('401'))
    })

    // 401 에러 처리 (인증 실패) - 서버 메시지 우선 사용
    if (status === 401 ||
        error.message.includes('401') ||
        (error.code === 'ERR_BAD_REQUEST' && error.message.includes('401'))) {
      console.log('🔍 401 에러 처리 중')
      // 서버에서 보낸 메시지가 있으면 사용, 없으면 기본 메시지
      errorMessage.value = serverMessage || '이메일 또는 비밀번호가 올바르지 않습니다.'
    } else if (status === 400) {
      console.log('🔍 400 에러 처리 중')
      // 400 Bad Request - 잘못된 요청
      if (errorData?.message) {
        errorMessage.value = errorData.message
      } else if (errorData?.data?.message) {
        errorMessage.value = errorData.data.message
      } else {
        errorMessage.value = '입력한 정보를 다시 확인해주세요.'
      }
    } else if (status === 404) {
      console.log('🔍 404 에러 처리 중')
      errorMessage.value = '존재하지 않는 사용자입니다.'
    } else if (status === 500) {
      console.log('🔍 500 에러 처리 중')
      errorMessage.value = '서버 내부 오류가 발생했습니다. 잠시 후 다시 시도해주세요.'
    } else if (status === 502 || status === 503) {
      console.log('🔍 502/503 에러 처리 중')
      errorMessage.value = '서버에 일시적인 문제가 있습니다. 잠시 후 다시 시도해주세요.'
    } else if (error.code === 'NETWORK_ERROR' || error.message.includes('Network Error')) {
      console.log('🔍 네트워크 에러 처리 중')
      errorMessage.value = '네트워크 연결을 확인해주세요.'
    } else {
      console.log('🔍 기타 오류 처리 중')
      // 기타 오류 처리
      console.log('🔍 기타 오류 처리 - status:', status, 'code:', error.code, 'message:', error.message)

      // 서버에서 온 메시지가 있다면 사용, 없으면 일반적인 메시지
      if (serverMessage) {
        errorMessage.value = serverMessage
      } else if (errorData?.message) {
        errorMessage.value = errorData.message
      } else if (errorData?.data?.message) {
        errorMessage.value = errorData.data.message
      } else {
        errorMessage.value = 'ㅎㅇㅎㅇ'
      }
    }
  } finally {
    isLoading.value = false
  }
}
</script>
