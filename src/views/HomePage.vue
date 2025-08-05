<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
    <!-- Logo Section -->
    <div class="flex justify-center mb-8">
      <img 
        src="/images/nabang-logo.png" 
        alt="나방 로고" 
        class="w-24 h-24 object-contain"
      />
    </div>

    <!-- Hero Section -->
    <div class="text-center mb-16">
      <h1 class="text-3xl sm:text-5xl font-bold text-gray-800 mb-6 leading-snug">
        주의력 결핍을 해결하는 
        <span class="sm:hidden"><br /></span>
        <span class="text-orange-600">스마트 학습 도우미</span>
      </h1>
      <p class="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
        IoT 기기 '욕망의 고치'를 통해 온도, 습도, 조도, CO2, 집중도를 측정하여 
        순수 공부시간을 정확히 측정하고 학습 패턴을 분석해드립니다.
      </p>
      
      <!-- CTA Buttons -->
      <div class="flex flex-col sm:flex-row gap-4 justify-center items-center">
        <router-link 
          to="/login"
          class="bg-gradient-to-r from-orange-500 to-orange-600 hover:from-orange-600 hover:to-orange-700 text-white px-8 py-4 rounded-2xl font-bold text-lg transition-all transform hover:scale-105 shadow-lg"
        >
          🚀 지금 시작하기
        </router-link>
        <button 
          @click="scrollToFeatures"
          class="bg-white hover:bg-gray-50 text-orange-600 px-8 py-4 rounded-2xl font-bold text-lg border-2 border-orange-200 hover:border-orange-300 transition-all"
        >
          📖 더 알아보기
        </button>
      </div>
    </div>

    <!-- Device Introduction -->
    <div class="bg-white rounded-3xl shadow-xl p-8 mb-16" ref="featuresSection">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
        <div>
          <h2 class="text-3xl font-bold text-gray-800 mb-6">🏺 욕망의 고치</h2>
          <p class="text-lg text-gray-600 mb-6">
            스마트폰 중독을 방지하고 최적의 학습 환경을 조성하는 혁신적인 IoT 기기입니다.
          </p>
          
          <div class="space-y-4 mb-8">
            <div class="flex items-center space-x-3">
              <div class="w-8 h-8 bg-orange-100 rounded-full flex items-center justify-center">
                <span class="text-orange-600">📱</span>
              </div>
              <span class="text-gray-700"><strong>스마트폰 잠금:</strong> 공부 시간 동안 스마트폰을 안전하게 보관</span>
            </div>
            <div class="flex items-center space-x-3">
              <div class="w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center">
                <span class="text-purple-600">🌡️</span>
              </div>
              <span class="text-gray-700"><strong>환경 센서:</strong> 온도, 습도, 조도, CO2 실시간 측정</span>
            </div>
            <div class="flex items-center space-x-3">
              <div class="w-8 h-8 bg-orange-100 rounded-full flex items-center justify-center">
                <span class="text-orange-600">🧠</span>
              </div>
              <span class="text-gray-700"><strong>집중도 분석:</strong> AI 기반 학습 집중도 실시간 분석</span>
            </div>
            <div class="flex items-center space-x-3">
              <div class="w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center">
                <span class="text-purple-600">⏰</span>
              </div>
              <span class="text-gray-700"><strong>순공시간 측정:</strong> 정확한 순수 공부시간 자동 계산</span>
            </div>
          </div>

          <div class="bg-gradient-to-r from-orange-500 to-purple-500 rounded-2xl p-6 text-white mb-6">
            <h3 class="text-xl font-bold mb-2">✨ 특별 기능</h3>
            <ul class="space-y-1 text-sm">
              <li>• 블루투스 연결로 간편한 설정</li>
              <li>• 학습 환경 최적화 알림</li>
              <li>• 개인 맞춤형 학습 패턴 분석</li>
              <li>• 친구들과 함께하는 스터디 모드</li>
            </ul>
          </div>

          <button 
            @click="handlePurchase"
            class="w-full bg-gradient-to-r from-orange-500 to-orange-600 hover:from-orange-600 hover:to-orange-700 text-white py-4 px-8 rounded-2xl font-bold text-lg transition-all transform hover:scale-105 shadow-lg"
          >
            🛒 기기 구매하기
          </button>
        </div>
        
        <div class="relative">
          <div class="bg-gradient-to-br from-orange-100 via-purple-100 to-orange-100 rounded-3xl p-8 h-96 flex items-center justify-center relative overflow-hidden">
            <div class="absolute inset-0 bg-gradient-to-br from-orange-200/30 to-purple-200/30 rounded-3xl"></div>
            <div class="relative z-10 text-center">
              <div class="text-8xl mb-4">🏺</div>
              <div class="text-2xl mb-2">📱</div>
              <div class="flex justify-center space-x-2 text-sm">
                <span class="bg-white/80 px-2 py-1 rounded-full">🌡️ 22°C</span>
                <span class="bg-white/80 px-2 py-1 rounded-full">💧 45%</span>
                <span class="bg-white/80 px-2 py-1 rounded-full">💡 350lx</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Features -->
    <div class="grid md:grid-cols-3 gap-8 mb-16">
      <div class="bg-white rounded-xl shadow-md p-6 text-center hover:shadow-lg transition-shadow">
        <div class="w-16 h-16 bg-orange-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <span class="text-2xl">📊</span>
        </div>
        <h3 class="text-xl font-bold text-gray-800 mb-2">학습 통계</h3>
        <p class="text-gray-600">일별, 주별 학습 패턴을 한눈에 확인하고 목표 달성률을 추적하세요.</p>
      </div>
      <div class="bg-white rounded-xl shadow-md p-6 text-center hover:shadow-lg transition-shadow">
        <div class="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <span class="text-2xl">🤖</span>
        </div>
        <h3 class="text-xl font-bold text-gray-800 mb-2">AI 학습 코치</h3>
        <p class="text-gray-600">개인 맞춤형 학습 패턴 분석과 효율적인 공부 방법을 추천받으세요.</p>
      </div>
      <div class="bg-white rounded-xl shadow-md p-6 text-center hover:shadow-lg transition-shadow">
        <div class="w-16 h-16 bg-orange-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <span class="text-2xl">👥</span>
        </div>
        <h3 class="text-xl font-bold text-gray-800 mb-2">스터디 & 랭킹</h3>
        <p class="text-gray-600">친구들과 함께 공부하고 랭킹을 통해 동기부여를 받으세요.</p>
      </div>
    </div>

    <!-- Call to Action -->
    <div class="bg-gradient-to-r from-orange-500 to-purple-600 rounded-3xl p-8 text-center text-white mb-16">
      <h2 class="text-3xl font-bold mb-4">지금 바로 시작해보세요!</h2>
      <p class="text-xl mb-6 opacity-90">
        나방과 함께 효율적인 학습 습관을 만들어보세요
      </p>
      <div class="flex flex-col sm:flex-row gap-4 justify-center">
        <router-link 
          to="/signup"
          class="bg-white text-orange-600 px-8 py-4 rounded-2xl font-bold text-lg hover:bg-gray-100 transition-colors"
        >
          무료 회원가입
        </router-link>
        <router-link 
          to="/login"
          class="bg-transparent border-2 border-white text-white px-8 py-4 rounded-2xl font-bold text-lg hover:bg-white hover:text-orange-600 transition-colors"
        >
          로그인
        </router-link>
      </div>
    </div>

    <!-- Privacy Notice -->
    <div class="bg-purple-50 border border-purple-200 rounded-xl p-6 text-center">
      <h3 class="text-lg font-bold text-purple-800 mb-2">🔒 개인정보 보호</h3>
      <p class="text-purple-700">
        소음, 센서 데이터, 집중력 등 민감정보는 분석 후 즉시 폐기되어 안전하게 보호됩니다.
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const featuresSection = ref(null)

const handlePurchase = () => {
  // 구매 버튼 클릭 시 아무 동작 안함 (요청사항)
  console.log('구매 버튼 클릭됨')
}

const scrollToFeatures = () => {
  featuresSection.value?.scrollIntoView({ behavior: 'smooth' })
}
</script>
