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
            <label class="block text-sm font-medium text-gray-700 mb-2">아이디</label>
            <input 
              v-model="signupForm.username"
              type="text" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              placeholder="아이디를 입력하세요"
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
        </div>
        <button 
          type="submit"
          class="w-full bg-orange-500 hover:bg-orange-600 text-white py-3 rounded-lg font-medium mt-6 transition-colors"
        >
          회원가입
        </button>
      </form>
      <div class="text-center mt-6">
        <button 
          @click="$emit('navigate', 'login')"
          class="text-orange-600 hover:text-orange-700 font-medium"
        >
          이미 계정이 있으신가요? 로그인
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const emit = defineEmits(['signup', 'navigate'])

const signupForm = reactive({
  username: '',
  nickname: '',
  password: '',
  confirmPassword: ''
})

const handleSignup = () => {
  if (signupForm.username && signupForm.nickname && signupForm.password && signupForm.confirmPassword) {
    if (signupForm.password === signupForm.confirmPassword) {
      emit('signup', signupForm)
      Object.keys(signupForm).forEach(key => signupForm[key] = '')
    }
  }
}
</script>
