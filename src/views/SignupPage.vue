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
        <h2 class="text-2xl font-bold text-gray-800">회원가입</h2>
      </div>
      
      <!-- 에러 메시지 표시 -->
      <div v-if="errorMessage" class="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded-lg">
        {{ errorMessage }}
      </div>
      
      <!-- 성공 메시지 표시 -->
      <div v-if="successMessage" class="mb-4 p-3 bg-green-100 border border-green-400 text-green-700 rounded-lg">
        {{ successMessage }}
      </div>
      
      <form @submit.prevent="handleSignup">
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">이메일</label>
            <div class="flex space-x-2">
              <input 
                v-model="signupForm.email"
                type="email" 
                class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                placeholder="이메일을 입력하세요"
                required
              >
              <button 
                type="button"
                @click="sendVerificationEmail"
                :disabled="!signupForm.email || !signupForm.password || !signupForm.confirmPassword || !signupForm.nickname || isEmailSending"
                class="bg-purple-500 hover:bg-purple-600 text-white px-4 py-3 rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap"
              >
                {{ isEmailSending ? '전송 중...' : '인증' }}
              </button>
            </div>
            <div v-if="emailSent" class="mt-2 text-sm text-green-600">
              ✅ 인증 이메일이 전송되었습니다. 이메일을 확인해주세요.
            </div>
          </div>

          <!-- 인증번호 입력 필드 (이메일 전송 후에만 표시) -->
          <div v-if="emailSent" class="space-y-2">
            <label class="block text-sm font-medium text-gray-700 mb-2">인증번호</label>
            <div class="flex space-x-2">
              <input 
                v-model="signupForm.verificationCode"
                type="text" 
                maxlength="9"
                class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent font-mono"
                placeholder="XXXX-XXXX"
                @input="formatVerificationCode"
                @keypress="allowOnlyAlphanumeric"
              >
              <button 
                type="button"
                @click="verifyCode"
                :disabled="!signupForm.verificationCode || signupForm.verificationCode.length < 8 || isVerifying"
                class="bg-green-500 hover:bg-green-600 text-white px-4 py-3 rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap"
              >
                {{ isVerifying ? '확인 중...' : '확인' }}
              </button>
            </div>
            <div v-if="verificationStatus === 'success'" class="text-sm text-green-600">
              ✅ 이메일 인증이 완료되었습니다.
            </div>
            <div v-if="verificationStatus === 'error'" class="text-sm text-red-600">
              ❌ 인증번호가 올바르지 않습니다. 다시 확인해주세요.
            </div>
            <div class="text-xs text-gray-500">
              인증번호가 오지 않았나요? 
              <button 
                type="button"
                @click="sendVerificationEmail"
                :disabled="isEmailSending"
                class="text-purple-600 hover:text-purple-700 underline"
              >
                재전송
              </button>
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">비밀번호</label>
            <div class="relative">
              <input 
                v-model="signupForm.password"
                :type="showPassword ? 'text' : 'password'"
                class="w-full px-4 py-3 pr-12 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                placeholder="비밀번호를 입력하세요 (8~15자, 영문+숫자+특수문자)"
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
            <div class="text-xs text-gray-500 mt-1">
              비밀번호는 8~15자리이며 영문, 숫자, 특수문자를 포함해야 합니다
            </div>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">비밀번호 확인</label>
            <div class="relative">
              <input 
                v-model="signupForm.confirmPassword"
                :type="showConfirmPassword ? 'text' : 'password'"
                class="w-full px-4 py-3 pr-12 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                :class="{
                  'border-red-300 focus:ring-red-500': signupForm.confirmPassword && !passwordsMatch,
                  'border-green-300 focus:ring-green-500': signupForm.confirmPassword && passwordsMatch
                }"
                placeholder="비밀번호를 다시 입력하세요."
                required
              >
              <button 
                type="button"
                @click="toggleConfirmPassword"
                class="absolute inset-y-0 right-0 pr-3 flex items-center text-gray-400 hover:text-gray-600"
              >
                <svg v-if="showConfirmPassword" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.878 9.878L3 3m6.878 6.878L21 21"></path>
                </svg>
                <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path>
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"></path>
                </svg>
              </button>
            </div>
            <div v-if="signupForm.confirmPassword && !passwordsMatch" class="text-xs text-red-500 mt-1">
              ❌ 비밀번호가 일치하지 않습니다.
            </div>
            <div v-else-if="signupForm.confirmPassword && passwordsMatch" class="text-xs text-green-500 mt-1">
              ✅ 비밀번호가 일치합니다.
            </div>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">닉네임</label>
            <input 
              v-model="signupForm.nickname"
              type="text" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              placeholder="닉네임을 입력하세요."
              required
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">기기 ID</label>
            <input 
              v-model="signupForm.deviceId"
              type="text" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              placeholder="기기 ID를 입력하세요."
              required
              min="1"
              step="1"
            >
          </div>
        </div>
        <button 
          type="submit"
          :disabled="isLoading || verificationStatus !== 'success'"
          class="w-full bg-orange-500 hover:bg-orange-600 disabled:bg-gray-400 text-white py-3 rounded-lg font-medium mt-6 transition-colors"
        >
          {{ isLoading ? '회원가입 중...' : '회원가입 완료' }}
        </button>
        <div v-if="verificationStatus !== 'success'" class="text-center mt-2 text-sm text-gray-500">
          이메일 인증을 완료해주세요
        </div>
      </form>
      <div class="text-center mt-6">
        <router-link 
          to="/login"
          class="text-orange-600 hover:text-orange-700 font-medium"
        >
          이미 계정이 있으신가요? 로그인
        </router-link>
      </div>
    </div>

    <!-- 로그인 페이지 이동 확인 모달 -->
    <div v-if="showLoginRedirectModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm">
      <div class="bg-white rounded-3xl p-8 max-w-md w-full mx-4 border border-gray-200 shadow-2xl transform transition-all">
        <div class="text-center mb-6">
          <div class="w-16 h-16 bg-gradient-to-br from-green-500 to-green-600 rounded-full flex items-center justify-center mx-auto mb-4 shadow-lg">
            <span class="text-white text-xl">🎉</span>
          </div>
          <h2 class="text-2xl font-bold text-gray-800 mb-2">회원가입 완료!</h2>
          <p class="text-gray-600">성공적으로 회원가입이 완료되었습니다.</p>
        </div>

        <div class="bg-orange-50 rounded-2xl p-4 mb-6 border border-orange-100">
          <p class="text-center text-orange-700 font-medium">
            로그인 페이지로 이동하시겠습니까?
          </p>
        </div>

        <div class="flex space-x-4">
          <button
              @click="stayOnPage"
              class="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-700 py-3 rounded-2xl font-semibold transition-all border border-gray-200 hover:shadow-md"
          >
            아니오
          </button>
          <button
              @click="goToLogin"
              class="flex-1 bg-gradient-to-r from-orange-500 to-orange-600 hover:from-orange-600 hover:to-orange-700 text-white py-3 rounded-2xl font-semibold transition-all shadow-md hover:shadow-lg transform hover:scale-105"
          >
            예, 로그인하러 가기
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { computed } from 'vue'
import { authService } from '../services/authService.js'

const router = useRouter()
const emit = defineEmits(['signup'])

const signupForm = reactive({
  email: '',
  password: '',
  confirmPassword: '',
  nickname: '',
  deviceId: '',
  verificationCode: ''
})

const isEmailSending = ref(false)
const emailSent = ref(false)
const isVerifying = ref(false)
const isLoading = ref(false)
const verificationStatus = ref('') // 'success', 'error', ''
const errorMessage = ref('')
const successMessage = ref('')

const showPassword = ref(false)
const showConfirmPassword = ref(false)

const passwordsMatch = computed(() => {
  return signupForm.password === signupForm.confirmPassword && signupForm.password !== ''
})

const togglePassword = () => {
  showPassword.value = !showPassword.value
}

const toggleConfirmPassword = () => {
  showConfirmPassword.value = !showConfirmPassword.value
}

const sendVerificationEmail = async () => {
  if (!signupForm.email || !signupForm.password || !signupForm.confirmPassword || !signupForm.nickname || !signupForm.deviceId) {
    errorMessage.value = '모든 필드를 입력해주세요.'
    return
  }
  
  if (!passwordsMatch.value) {
    errorMessage.value = '비밀번호가 일치하지 않습니다.'
    return
  }
  
  // 비밀번호 정규식 검증
  const passwordRegex = /^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,15}$/
  if (!passwordRegex.test(signupForm.password)) {
    errorMessage.value = '비밀번호는 8~15자리이며 영문, 숫자, 특수문자를 포함해야 합니다.'
    return
  }
  
  isEmailSending.value = true
  verificationStatus.value = ''
  errorMessage.value = ''
  
  try {
    // 실제 회원가입 정보로 인증코드 발송
    await authService.signup(signupForm)
    
    emailSent.value = true
    successMessage.value = '인증 이메일이 전송되었습니다. 이메일을 확인해주세요.'
    console.log('이메일 인증 요청 성공:', signupForm.email)
    
  } catch (error) {
    console.error('이메일 전송 실패:', error)
    if (error.response?.data?.message) {
      errorMessage.value = error.response.data.message
    } else {
      errorMessage.value = '인증 이메일 전송에 실패했습니다. 다시 시도해주세요.'
    }
  } finally {
    isEmailSending.value = false
  }
}

const verifyCode = async () => {
  if (!signupForm.verificationCode || signupForm.verificationCode.length < 8) return
  
  isVerifying.value = true
  errorMessage.value = ''
  
  try {
    // 하이픈을 제거하지 않고 원본 그대로 사용
    let cleanCode = signupForm.verificationCode.trim()
    
  
    
    // 인증 코드 확인
    await authService.verifySignup(signupForm.email, cleanCode)
    
    verificationStatus.value = 'success'
    successMessage.value = '이메일 인증이 완료되었습니다! 이제 회원가입을 완료해주세요.'
    console.log('인증 성공:', cleanCode)
    
  } catch (error) {
    console.error('인증번호 확인 실패:', error)
    console.error('에러 응답:', error.response?.data)
    verificationStatus.value = 'error'
    
    if (error.response?.data?.message) {
      errorMessage.value = error.response.data.message
    } else {
      errorMessage.value = '인증번호가 올바르지 않습니다. 다시 확인해주세요.'
    }
  } finally {
    isVerifying.value = false
  }
}

const formatVerificationCode = (event) => {
  // 영문 대소문자와 숫자만 입력 허용 (하이픈 제외)
  let value = event.target.value.replace(/[^A-Za-z0-9]/g, '')
  
  // 4자리 입력 후 하이픈 자동 추가
  if (value.length >= 4) {
    value = value.slice(0, 4) + '-' + value.slice(4)
  }
  
  // 최대 8자리 (하이픈 제외)로 제한
  if (value.length > 9) {
    value = value.slice(0, 9)
  }
  
  signupForm.verificationCode = value
  
  // 디버깅을 위한 로그 추가
  console.log('원본 입력값:', event.target.value)
  console.log('정리된 값:', value)
  console.log('현재 verificationCode:', signupForm.verificationCode)
  
  // 인증 상태 초기화 (새로 입력할 때)
  if (verificationStatus.value) {
    verificationStatus.value = ''
  }
}

const allowOnlyAlphanumeric = (event) => {
  // 키보드 입력만 허용
  if (event.key.length === 1 && !/^[A-Za-z0-9]$/.test(event.key)) {
    event.preventDefault()
  }
}

const handleSignup = async () => {
  // 이미 인증이 완료된 상태이므로 회원가입은 이미 완료됨
  if (verificationStatus.value === 'success') {
    successMessage.value = '회원가입이 완료되었습니다!'
    showLoginRedirectModal.value = true // 모달 표시

  } else {
    errorMessage.value = '이메일 인증을 완료해주세요.'
  }
}

// 로그인 페이지 이동 확인 모달 관련 상태
const showLoginRedirectModal = ref(false)

// 로그인 페이지로 이동
const goToLogin = () => {
  showLoginRedirectModal.value = false
  router.push('/login')
}

// 현재 페이지에 머무르기
const stayOnPage = () => {
  showLoginRedirectModal.value = false
}
</script>
