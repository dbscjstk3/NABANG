<template>
  <div class="max-w-md mx-auto px-4 py-16">
    <div class="bg-white rounded-2xl shadow-lg p-8">
      <div class="text-center mb-8">
        <div class="flex justify-center mb-4">
          <img 
            src="/images/nabang-logo.png" 
            alt="나방 로고" 
            class="w-16 h-16 object-contain"
          />
        </div>
        <h2 class="text-2xl font-bold text-gray-800">회원가입</h2>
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
              >
              <button 
                type="button"
                @click="sendVerificationEmail"
                :disabled="!signupForm.email || isEmailSending"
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
                class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                placeholder="9자리 인증번호를 입력하세요"
                @input="formatVerificationCode"
              >
              <button 
                type="button"
                @click="verifyCode"
                :disabled="!signupForm.verificationCode || signupForm.verificationCode.length !== 9 || isVerifying"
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
            <input 
              v-model="signupForm.password"
              type="password" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              placeholder="비밀번호를 입력하세요"
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">비밀번호 확인</label>
            <input 
              v-model="signupForm.confirmPassword"
              type="password" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              placeholder="비밀번호를 다시 입력하세요"
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">닉네임</label>
            <input 
              v-model="signupForm.nickname"
              type="text" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              placeholder="닉네임을 입력하세요"
            >
          </div>
        </div>
        <button 
          type="submit"
          :disabled="emailSent && verificationStatus !== 'success'"
          class="w-full bg-orange-500 hover:bg-orange-600 text-white py-3 rounded-lg font-medium mt-6 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          회원가입
        </button>
        <div v-if="emailSent && verificationStatus !== 'success'" class="text-center mt-2 text-sm text-gray-500">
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
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'

const emit = defineEmits(['signup'])

const signupForm = reactive({
  email: '',
  password: '',
  confirmPassword: '',
  nickname: '',
  verificationCode: ''
})

const isEmailSending = ref(false)
const emailSent = ref(false)
const isVerifying = ref(false)
const verificationStatus = ref('') // 'success', 'error', ''

const sendVerificationEmail = async () => {
  if (!signupForm.email) return
  
  isEmailSending.value = true
  verificationStatus.value = '' // 상태 초기화
  
  try {
    await new Promise(resolve => setTimeout(resolve, 2000)) // 시뮬레이션
    emailSent.value = true
    console.log('이메일 인증 요청:', signupForm.email)
  } catch (error) {
    console.error('이메일 전송 실패:', error)
  } finally {
    isEmailSending.value = false
  }
}

const verifyCode = async () => {
  if (!signupForm.verificationCode || signupForm.verificationCode.length !== 9) return
  
  isVerifying.value = true
  
  try {
    await new Promise(resolve => setTimeout(resolve, 1500)) // 시뮬레이션
    
    // 시뮬레이션: 70% 확률로 성공
    const isSuccess = Math.random() > 0.3
    
    if (isSuccess) {
      verificationStatus.value = 'success'
      console.log('인증 성공:', signupForm.verificationCode)
    } else {
      verificationStatus.value = 'error'
      console.log('인증 실패:', signupForm.verificationCode)
    }
    
  } catch (error) {
    console.error('인증번호 확인 실패:', error)
    verificationStatus.value = 'error'
  } finally {
    isVerifying.value = false
  }
}

const formatVerificationCode = (event) => {
  // 숫자만 입력 허용
  const value = event.target.value.replace(/[^0-9]/g, '')
  signupForm.verificationCode = value
  
  // 인증 상태 초기화 (새로 입력할 때)
  if (verificationStatus.value) {
    verificationStatus.value = ''
  }
}

const handleSignup = () => {
  if (signupForm.email && signupForm.password && signupForm.confirmPassword && signupForm.nickname) {
    if (signupForm.password === signupForm.confirmPassword) {
      // 이메일 인증이 필요한 경우 체크
      if (emailSent.value && verificationStatus.value !== 'success') {
        alert('이메일 인증을 완료해주세요.')
        return
      }
      
      emit('signup', signupForm)
      Object.keys(signupForm).forEach(key => signupForm[key] = '')
      
      // 상태 초기화
      emailSent.value = false
      verificationStatus.value = ''
    } else {
      alert('비밀번호가 일치하지 않습니다.')
    }
  }
}
</script>
