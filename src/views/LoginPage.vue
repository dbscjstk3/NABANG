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
        <h2 class="text-2xl font-bold text-gray-800">로그인</h2>
      </div>
      <form @submit.prevent="handleLogin">
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">아이디</label>
            <input 
              v-model="loginForm.username"
              type="text" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              placeholder="아이디를 입력하세요"
            >
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">비밀번호</label>
            <input 
              v-model="loginForm.password"
              type="password" 
              class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-transparent"
              placeholder="비밀번호를 입력하세요"
            >
          </div>
        </div>
        <button 
          type="submit"
          class="w-full bg-orange-500 hover:bg-orange-600 text-white py-3 rounded-lg font-medium mt-6 transition-colors"
        >
          로그인
        </button>
      </form>
      <div class="text-center mt-6">
        <button 
          @click="$emit('navigate', 'signup')"
          class="text-orange-600 hover:text-orange-700 font-medium"
        >
          회원가입
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'

const emit = defineEmits(['login', 'navigate'])

const loginForm = reactive({
  username: '',
  password: ''
})

const handleLogin = () => {
  if (loginForm.username && loginForm.password) {
    emit('login', loginForm)
    loginForm.username = ''
    loginForm.password = ''
  }
}
</script>
