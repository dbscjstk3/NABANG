<template>
  <div class="min-h-screen bg-gradient-to-b from-purple-50 via-violet-100 to-violet-200">
    <!-- Hero Section -->
    <div class="relative overflow-hidden">
      <div class="relative max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 pt-52 pb-44">
        <!-- Logo & Brand -->
        <div class="text-center mb-16">
          <h1 class="text-3xl md:text-5xl font-black text-gray-700 mb-6 leading-tight tracking-tighter">
            <span class="relative text-indigo-600">
              나
              <span class="absolute -top-3 left-1/3 transform -translate-x-1/2 text-black text-sm">•</span>
            </span><span class="text-gray-700">만의 공부</span>
            <span class="relative text-purple-600">
              방
              <span class="absolute -top-3 left-1/2 transform -translate-x-1/2 text-black text-sm">•</span>
            </span><span class="text-gray-700">법</span>
          </h1>

          <h2 class="text-4xl md:text-7xl font-black mb-8 leading-tight">
            <span class="bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
              나방
            </span>
          </h2>

          <p class="text-xl md:text-2xl text-slate-600 mb-12 max-w-4xl mx-auto leading-relaxed">
            IoT 기반 집중력 분석으로 <strong class="text-slate-800">순수 공부시간</strong>을 정확히 측정<br/>
          </p>

          <!-- CTA Buttons -->
          <div class="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <router-link
                to="/login"
                class="group relative px-9 py-4 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-2xl font-bold text-lg transition-all duration-300 hover:shadow-2xl hover:shadow-indigo-500/25 hover:-translate-y-1"
            >
              <span class="relative z-10">지금 시작하기</span>
              <div class="absolute inset-0 bg-gradient-to-r from-indigo-700 to-purple-700 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
            </router-link>
            <button
                @click="scrollToFeatures"
                class="px-10 py-4 bg-white/80 backdrop-blur-sm text-slate-700 rounded-2xl font-bold text-lg border border-slate-200 hover:bg-white hover:shadow-xl hover:-translate-y-1 transition-all duration-300"
            >
              더 알아보기
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Device Showcase -->
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20" ref="featuresSection">
      <div class="bg-white/60 backdrop-blur-sm rounded-3xl shadow-2xl border border-white/20 overflow-hidden">
        <div class="grid lg:grid-cols-2 gap-0">
          <!-- Content -->
          <div class="p-12 lg:p-16">
            <div class="inline-flex items-center px-4 py-2 bg-gradient-to-r from-indigo-100 to-purple-100 rounded-full text-indigo-700 font-semibold text-sm mb-6">
              🏺 IoT Device
            </div>

            <h2 class="text-4xl font-black text-slate-800 mb-6">
              욕망의 고치
            </h2>

            <p class="text-lg text-slate-600 mb-8 leading-relaxed">
              스마트폰 중독을 방지하고 최적의 학습 환경을 조성하는
              <strong class="text-slate-800">혁신적인 IoT 학습 도우미</strong>입니다.
            </p>

            <!-- Features Grid -->
            <div class="grid grid-cols-1 gap-4 mb-10">
              <div class="flex items-center space-x-4 p-4 bg-slate-50 rounded-xl">
                <div class="w-12 h-12 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center">
                  <span class="text-white text-xl">📱</span>
                </div>
                <div>
                  <h4 class="font-bold text-slate-800">스마트폰 격리</h4>
                  <p class="text-slate-600 text-sm">공부 시간 동안 완전 차단</p>
                </div>
              </div>

              <div class="flex items-center space-x-4 p-4 bg-slate-50 rounded-xl">
                <div class="w-12 h-12 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-xl flex items-center justify-center">
                  <span class="text-white text-xl">🌡️</span>
                </div>
                <div>
                  <h4 class="font-bold text-slate-800">환경 모니터링</h4>
                  <p class="text-slate-600 text-sm">온도, 습도, 조도, CO2 실시간 측정</p>
                </div>
              </div>

              <div class="flex items-center space-x-4 p-4 bg-slate-50 rounded-xl">
                <div class="w-12 h-12 bg-gradient-to-br from-purple-500 to-pink-600 rounded-xl flex items-center justify-center">
                  <span class="text-white text-xl">🧠</span>
                </div>
                <div>
                  <h4 class="font-bold text-slate-800">AI 집중도 분석</h4>
                  <p class="text-slate-600 text-sm">실시간 학습 집중도 측정 및 분석</p>
                </div>
              </div>
            </div>

            <button
                @click="handlePurchase"
                class="w-full bg-gradient-to-r from-slate-800 to-slate-900 text-white py-4 px-8 rounded-2xl font-bold text-lg hover:shadow-2xl hover:shadow-slate-500/25 transition-all duration-300 hover:-translate-y-1"
            >
              🛒 기기 구매하기
            </button>
          </div>

          <!-- Visual -->
          <div class="relative bg-gradient-to-br from-indigo-500 via-purple-600 to-pink-500 p-12 lg:p-16 flex items-center justify-center">
            <div class="relative">
              <!-- Main Device -->
              <div class="w-80 h-80 flex items-center justify-center relative">
                <img
                  src="/images/gochi-image.png"
                  alt="나방 IoT Device"
                  class="w-full h-full object-contain"
                />

                <!-- Sensor Data -->
                <div class="absolute -bottom-8 left-1/2 transform -translate-x-1/2 flex space-x-2">
                  <div class="bg-white/90 backdrop-blur-sm px-3 py-1 rounded-full text-xs font-semibold text-slate-700">
                    🌡️ 22°C
                  </div>
                  <div class="bg-white/90 backdrop-blur-sm px-3 py-1 rounded-full text-xs font-semibold text-slate-700">
                    💧 45%
                  </div>
                  <div class="bg-white/90 backdrop-blur-sm px-3 py-1 rounded-full text-xs font-semibold text-slate-700">
                    💡 350lx
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Features Section -->
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
      <div class="text-center mb-16">
        <h2 class="text-4xl font-black text-slate-800 mb-4">
          왜 <span class="bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">나방</span>인가요?
        </h2>
        <p class="text-xl text-slate-600 max-w-3xl mx-auto">
          단순한 시간 측정을 넘어, AI 기반 학습 패턴 분석으로 진정한 학습 효율을 제공합니다
        </p>
      </div>

      <div class="grid md:grid-cols-3 gap-8">
        <div class="group bg-white/60 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:shadow-2xl hover:shadow-indigo-500/10 transition-all duration-300 hover:-translate-y-2">
          <div class="w-16 h-16 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-2xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform duration-300">
            <span class="text-2xl text-white">📊</span>
          </div>
          <h3 class="text-xl font-bold text-slate-800 mb-4 text-center">정밀한 학습 분석</h3>
          <p class="text-slate-600 text-center leading-relaxed">
            환경 데이터와 집중도를 종합하여 순수 공부시간을 정확히 측정하고 개인별 최적 학습 패턴을 제시합니다.
          </p>
        </div>

        <div class="group bg-white/60 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:shadow-2xl hover:shadow-purple-500/10 transition-all duration-300 hover:-translate-y-2">
          <div class="w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-600 rounded-2xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform duration-300">
            <span class="text-2xl text-white">🤖</span>
          </div>
          <h3 class="text-xl font-bold text-slate-800 mb-4 text-center">AI 학습 코치</h3>
          <p class="text-slate-600 text-center leading-relaxed">
            머신러닝 기반 개인 맞춤형 학습 가이드와 집중력 향상을 위한 실시간 피드백을 제공합니다.
          </p>
        </div>

        <div class="group bg-white/60 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:shadow-2xl hover:shadow-emerald-500/10 transition-all duration-300 hover:-translate-y-2">
          <div class="w-16 h-16 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-2xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform duration-300">
            <span class="text-2xl text-white">👥</span>
          </div>
          <h3 class="text-xl font-bold text-slate-800 mb-4 text-center">소셜 스터디</h3>
          <p class="text-slate-600 text-center leading-relaxed">
            친구들과 함께하는 스터디룸과 실시간 랭킹 시스템으로 지속적인 학습 동기를 부여합니다.
          </p>
        </div>
      </div>
    </div>

    <!-- CTA Section -->
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
      <div class="relative bg-gradient-to-r from-slate-900 via-indigo-900 to-purple-900 rounded-3xl p-12 text-center overflow-hidden">
        <div class="relative z-10">
          <h2 class="text-4xl font-black text-white mb-6">
            지금 바로 시작하세요
          </h2>
          <p class="text-xl text-slate-300 mb-8 max-w-2xl mx-auto">
            나방과 함께 효율적인 학습 습관을 만들고, 진정한 학습 성과를 경험해보세요
          </p>

          <div class="flex flex-col sm:flex-row gap-4 justify-center">
            <router-link
                to="/signup"
                class="bg-white text-slate-900 px-8 py-4 rounded-2xl font-bold text-lg hover:bg-slate-100 transition-all duration-300 hover:shadow-2xl hover:-translate-y-1"
            >
              무료 회원가입
            </router-link>
            <router-link
                to="/login"
                class="bg-transparent border-2 border-white/30 text-white px-8 py-4 rounded-2xl font-bold text-lg hover:bg-white/10 hover:border-white/50 transition-all duration-300"
            >
              로그인
            </router-link>
          </div>
        </div>
      </div>
    </div>

    <!-- Privacy Notice -->
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 pb-20">
      <div class="bg-slate-100/80 backdrop-blur-sm border border-slate-200/50 rounded-2xl p-8 text-center">
        <div class="inline-flex items-center justify-center w-12 h-12 bg-slate-200 rounded-xl mb-4">
          <span class="text-slate-600 text-xl">🔒</span>
        </div>
        <h3 class="text-lg font-bold text-slate-800 mb-2">개인정보 보호</h3>
        <p class="text-slate-600 leading-relaxed">
          모든 센서 데이터와 학습 정보는 개인정보보호법에 따라 암호화되어 처리되며,<br/>
          분석 완료 후 즉시 안전하게 폐기됩니다.
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const featuresSection = ref(null)

const handlePurchase = () => {
  // 구매 버튼 클릭 시 아무 동작 안함 (요청사항)
  console.log('구매 버튼 클릭됨')
}

const scrollToFeatures = () => {
  featuresSection.value?.scrollIntoView({ behavior: 'smooth' })
}

</script>
