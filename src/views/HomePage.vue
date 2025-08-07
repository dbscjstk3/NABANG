<template>
  <div class="min-h-screen bg-white">
    <!-- Hero Section -->
    <div class="relative overflow-hidden bg-gradient-to-br from-orange-400 via-orange-500 to-orange-600 min-h-[70vh] lg:h-[75vh]">
      <!-- Background Decorations -->
      <div class="absolute inset-0 overflow-hidden">
        <div class="absolute top-20 left-16 w-8 h-8 bg-white/20 rounded-full shadow-lg"></div>
        <div class="absolute top-8 right-20 w-4 h-4 bg-white/30 rounded-full shadow-lg"></div>
        <div class="absolute bottom-32 left-8 w-6 h-6 bg-white/25 rounded-full shadow-lg"></div>
        <div class="absolute bottom-16 right-32 w-8 h-8 bg-white/20 rounded-full shadow-lg"></div>
        <div class="absolute top-1/2 left-20 w-3 h-3 bg-white/30 rounded-full shadow-lg"></div>
        <div class="absolute top-1/3 right-16 w-4 h-4 bg-white/25 rounded-full shadow-lg"></div>
        <div class="absolute bottom-1/3 right-8 w-5 h-5 bg-white/20 rounded-full shadow-lg"></div>
      </div>

      <div class="relative max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 lg:py-12">
        <div class="flex flex-col lg:grid lg:grid-cols-2 gap-8 lg:gap-16 items-center min-h-[60vh]">
          <!-- Left Content -->
          <div class="text-white text-center lg:text-left lg:ml-8 order-2 lg:order-1">
            <!-- Tag -->
            <div class="inline-flex items-center bg-white/20 backdrop-blur-sm rounded-full px-4 py-2 mb-6 border border-white/30 shadow-xl hover:shadow-2xl transition-all duration-200">
              <span class="text-white font-medium text-sm drop-shadow-lg">성인 ADHD 특화 솔루션</span>
            </div>

            <!-- Main Title -->
            <div class="mb-6 relative">
              <h1 class="text-white text-3xl sm:text-4xl lg:text-5xl font-black mb-1 leading-tight text-shadow-xl drop-shadow-xl">
                나만의 공부 방법
              </h1>
              <div class="relative">
                <h1 class="text-yellow-300 text-4xl sm:text-5xl lg:text-6xl font-black leading-tight ml-12 sm:ml-16 lg:ml-24 text-shadow-2xl drop-shadow-2xl">
                  나방
                </h1>
              </div>
            </div>

            <!-- Description -->
            <div class="mb-6">
              <p class="text-white text-sm sm:text-base leading-relaxed font-normal drop-shadow-lg text-shadow-md">
                AIoT 기반 스마트 학습 집중 관리 플랫폼으로
              </p>
              <p class="text-white text-sm sm:text-base leading-relaxed font-normal drop-shadow-lg text-shadow-md">
                욕망의 고치와 함께 진짜 집중력을 키워보세요
              </p>
            </div>

            <!-- Feature Tags -->
            <div class="flex flex-wrap gap-2 sm:gap-3 mb-8 justify-center lg:justify-start">
              <div class="flex items-center bg-white/20 backdrop-blur-sm rounded-full px-3 sm:px-4 py-2 border border-white/30 shadow-xl hover:shadow-2xl transition-all duration-200 hover:bg-white/25 hover:-translate-y-0.5">
                <span class="text-white text-xs sm:text-sm mr-2 drop-shadow-md">👁️</span>
                <span class="text-white font-medium text-xs sm:text-sm drop-shadow-lg text-shadow-sm">시선 추적 기반 순수 집중시간 측정</span>
              </div>
              <div class="flex items-center bg-white/20 backdrop-blur-sm rounded-full px-3 sm:px-4 py-2 border border-white/30 shadow-xl hover:shadow-2xl transition-all duration-200 hover:bg-white/25 hover:-translate-y-0.5">
                <span class="text-white text-xs sm:text-sm mr-2 drop-shadow-md">🤖</span>
                <span class="text-white font-medium text-xs sm:text-sm drop-shadow-lg text-shadow-sm">예지 AI 집중도 판단</span>
              </div>
              <div class="flex items-center bg-white/20 backdrop-blur-sm rounded-full px-3 sm:px-4 py-2 border border-white/30 shadow-xl hover:shadow-2xl transition-all duration-200 hover:bg-white/25 hover:-translate-y-0.5">
                <span class="text-white text-xs sm:text-sm mr-2 drop-shadow-md">🌡️</span>
                <span class="text-white font-medium text-xs sm:text-sm drop-shadow-lg text-shadow-sm">환경 자동 최적화</span>
              </div>
            </div>

            <!-- CTA Buttons -->
            <div class="flex flex-col sm:flex-row gap-3 justify-center lg:justify-start">
              <button 
                @click="scrollToFeatures"
                class="bg-white text-orange-500 px-6 py-2.5 rounded-full font-semibold text-sm hover:bg-gray-50 transition-all duration-200 flex items-center justify-center shadow-xl hover:shadow-2xl transform hover:scale-105 hover:-translate-y-1"
              >
                <span class="text-sm mr-2 drop-shadow-sm">📖</span>
                <span class="drop-shadow-sm font-bold">자세히 알아보기</span>
              </button>
              <router-link 
                to="/login"
                class="bg-orange-400 hover:bg-orange-500 text-white px-6 py-2.5 rounded-full font-semibold text-sm transition-all duration-200 flex items-center justify-center shadow-xl hover:shadow-2xl transform hover:scale-105 hover:-translate-y-1"
              >
                <span class="drop-shadow-lg font-bold">렌탈 상담받기</span>
                <span class="text-sm ml-2 drop-shadow-lg">→</span>
              </router-link>
            </div>
          </div>

          <!-- Right Device Mockup -->
          <div class="flex justify-center order-1 lg:order-2">
            <div class="relative">
              <!-- Device Frame -->
              <div class="w-56 h-72 sm:w-64 sm:h-80 lg:w-72 lg:h-80 bg-gradient-to-br from-yellow-300 to-yellow-400 rounded-2xl p-3 shadow-2xl transform rotate-2 hover:rotate-0 transition-transform duration-300 hover:shadow-3xl">
                <!-- Screen -->
                <div class="w-full h-full bg-gray-900 rounded-xl p-3 sm:p-4 flex flex-col shadow-inner">
                  <!-- Header -->
                  <div class="text-center mb-4 sm:mb-6">
                    <h3 class="text-base sm:text-lg font-bold text-yellow-400 drop-shadow-xl text-shadow-lg">욕망의 고치</h3>
                  </div>

                  <!-- Timer Display -->
                  <div class="flex-1 flex flex-col justify-center items-center">
                    <div class="flex items-center justify-center space-x-2 sm:space-x-4 mb-4 sm:mb-6">
                      <div class="text-center">
                        <div class="text-2xl sm:text-3xl font-bold text-orange-400 mb-1 drop-shadow-xl text-shadow-lg">04</div>
                        <div class="text-xs sm:text-sm text-gray-400 font-medium drop-shadow-md text-shadow-sm">HOUR</div>
                      </div>
                      <div class="text-center">
                        <div class="text-2xl sm:text-3xl font-bold text-blue-400 mb-1 drop-shadow-xl text-shadow-lg">12</div>
                        <div class="text-xs text-gray-400 font-medium drop-shadow-md text-shadow-sm">MIN</div>
                      </div>
                      <div class="text-center">
                        <div class="text-2xl sm:text-3xl font-bold text-green-400 mb-1 drop-shadow-xl text-shadow-lg">36</div>
                        <div class="text-xs text-gray-400 font-medium drop-shadow-md text-shadow-sm">SEC</div>
                      </div>
                    </div>

                    <div class="text-center mb-3 sm:mb-4">
                      <div class="text-sm sm:text-lg text-white font-medium drop-shadow-lg text-shadow-md">순 공부시간</div>
                    </div>

                    <div class="text-center">
                      <div class="text-xs text-gray-400 drop-shadow-md text-shadow-sm">티어: 애벌레 Lv.8</div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Floating Elements around device -->
              <div class="absolute -top-2 -right-2 w-4 h-4 sm:w-5 sm:h-5 bg-white/30 rounded-full animate-bounce shadow-xl"></div>
              <div class="absolute -bottom-2 -left-2 w-3 h-3 sm:w-4 sm:h-4 bg-white/30 rounded-full animate-bounce delay-1000 shadow-xl"></div>
              <div class="absolute top-1/2 -left-3 sm:-left-4 w-3 h-3 sm:w-4 sm:h-4 bg-white/25 rounded-full animate-bounce delay-500 shadow-xl"></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 3단계 여정 Section -->
    <div class="py-8 sm:py-12 bg-white" ref="featuresSection">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center mb-8 sm:mb-10">
          <h2 class="text-xl sm:text-2xl lg:text-3xl font-bold text-gray-900 mb-3 drop-shadow-lg text-shadow-md">
            나방과 함께하는 3단계 여정
          </h2>
          <p class="text-sm sm:text-base text-gray-600 drop-shadow-md text-shadow-sm">체계적인 학습 관리로 진짜 집중력을 키워보세요</p>
        </div>

        <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          <!-- Step 1 -->
          <div class="text-center group">
            <div class="w-14 h-14 sm:w-16 sm:h-16 bg-gradient-to-br from-orange-400 to-orange-500 rounded-2xl flex items-center justify-center mx-auto mb-3 group-hover:scale-110 transition-transform duration-300 shadow-xl hover:shadow-2xl">
              <span class="text-xl sm:text-2xl text-white font-bold drop-shadow-xl text-shadow-lg">1</span>
            </div>
            <h3 class="text-base sm:text-lg font-semibold text-gray-900 mb-2 drop-shadow-md text-shadow-sm">기기 연결</h3>
            <p class="text-gray-600 leading-relaxed text-sm drop-shadow-sm">
              욕망의 고치를 스마트폰과 연결하고<br>
              학습 환경을 설정합니다
            </p>
          </div>

          <!-- Step 2 -->
          <div class="text-center group">
            <div class="w-14 h-14 sm:w-16 sm:h-16 bg-gradient-to-br from-blue-400 to-blue-500 rounded-2xl flex items-center justify-center mx-auto mb-3 group-hover:scale-110 transition-transform duration-300 shadow-xl hover:shadow-2xl">
              <span class="text-xl sm:text-2xl text-white font-bold drop-shadow-xl text-shadow-lg">2</span>
            </div>
            <h3 class="text-base sm:text-lg font-semibold text-gray-900 mb-2 drop-shadow-md text-shadow-sm">집중 학습</h3>
            <p class="text-gray-600 leading-relaxed text-sm drop-shadow-sm">
              AI가 실시간으로 집중도를 분석하고<br>
              순수 공부시간을 측정합니다
            </p>
          </div>

          <!-- Step 3 -->
          <div class="text-center group sm:col-span-2 lg:col-span-1">
            <div class="w-14 h-14 sm:w-16 sm:h-16 bg-gradient-to-br from-green-400 to-green-500 rounded-2xl flex items-center justify-center mx-auto mb-3 group-hover:scale-110 transition-transform duration-300 shadow-xl hover:shadow-2xl">
              <span class="text-xl sm:text-2xl text-white font-bold drop-shadow-xl text-shadow-lg">3</span>
            </div>
            <h3 class="text-base sm:text-lg font-semibold text-gray-900 mb-2 drop-shadow-md text-shadow-sm">성장 분석</h3>
            <p class="text-gray-600 leading-relaxed text-sm drop-shadow-sm">
              학습 패턴을 분석하고<br>
              개인 맞춤형 피드백을 제공합니다
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- Features Section -->
    <div class="py-8 sm:py-12 bg-gray-50">
      <div class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="text-center mb-8 sm:mb-10">
          <h2 class="text-xl sm:text-2xl font-bold text-gray-900 mb-3 drop-shadow-lg text-shadow-md">
            왜 나방을 선택해야 할까요?
          </h2>
          <p class="text-sm sm:text-base text-gray-600 drop-shadow-md text-shadow-sm">ADHD 특화 솔루션으로 진짜 집중력을 키워보세요</p>
        </div>

        <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5">
          <div class="bg-white rounded-xl p-4 sm:p-5 text-center shadow-xl hover:shadow-2xl transition-all duration-300 border border-gray-100 hover:-translate-y-1">
            <div class="w-10 h-10 sm:w-12 sm:h-12 bg-orange-100 rounded-xl flex items-center justify-center mx-auto mb-3 shadow-lg">
              <span class="text-base sm:text-lg drop-shadow-md">📱</span>
            </div>
            <h3 class="text-sm sm:text-base font-semibold text-gray-900 mb-2 drop-shadow-md text-shadow-sm">스마트폰 차단</h3>
            <p class="text-gray-600 text-xs leading-relaxed drop-shadow-sm">공부 시간 동안 스마트폰을 물리적으로 차단하여 집중력을 높입니다</p>
          </div>

          <div class="bg-white rounded-xl p-4 sm:p-5 text-center shadow-xl hover:shadow-2xl transition-all duration-300 border border-gray-100 hover:-translate-y-1">
            <div class="w-10 h-10 sm:w-12 sm:h-12 bg-blue-100 rounded-xl flex items-center justify-center mx-auto mb-3 shadow-lg">
              <span class="text-base sm:text-lg drop-shadow-md">👁️</span>
            </div>
            <h3 class="text-sm sm:text-base font-semibold text-gray-900 mb-2 drop-shadow-md text-shadow-sm">시선 추적</h3>
            <p class="text-gray-600 text-xs leading-relaxed drop-shadow-sm">AI 기반 시선 추적으로 실제 집중 시간만 정확하게 측정합니다</p>
          </div>

          <div class="bg-white rounded-xl p-4 sm:p-5 text-center shadow-xl hover:shadow-2xl transition-all duration-300 border border-gray-100 hover:-translate-y-1">
            <div class="w-10 h-10 sm:w-12 sm:h-12 bg-green-100 rounded-xl flex items-center justify-center mx-auto mb-3 shadow-lg">
              <span class="text-base sm:text-lg drop-shadow-md">🌡️</span>
            </div>
            <h3 class="text-sm sm:text-base font-semibold text-gray-900 mb-2 drop-shadow-md text-shadow-sm">환경 최적화</h3>
            <p class="text-gray-600 text-xs leading-relaxed drop-shadow-sm">온도, 습도, 조도 등을 실시간 모니터링하여 최적의 학습 환경을 제공합니다</p>
          </div>

          <div class="bg-white rounded-xl p-4 sm:p-5 text-center shadow-xl hover:shadow-2xl transition-all duration-300 border border-gray-100 hover:-translate-y-1">
            <div class="w-10 h-10 sm:w-12 sm:h-12 bg-purple-100 rounded-xl flex items-center justify-center mx-auto mb-3 shadow-lg">
              <span class="text-base sm:text-lg drop-shadow-md">📊</span>
            </div>
            <h3 class="text-sm sm:text-base font-semibold text-gray-900 mb-2 drop-shadow-md text-shadow-sm">학습 분석</h3>
            <p class="text-gray-600 text-xs leading-relaxed drop-shadow-sm">개인 맞춤형 학습 패턴 분석과 성장 리포트를 제공합니다</p>
          </div>
        </div>
      </div>
    </div>

    <!-- CTA Section -->
    <div class="py-8 sm:py-12 bg-gradient-to-r from-orange-500 to-red-500">
      <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
        <h2 class="text-xl sm:text-2xl font-bold text-white mb-3 drop-shadow-xl text-shadow-lg">
          지금 바로 시작해보세요
        </h2>
        <p class="text-sm sm:text-base text-white/90 mb-6 drop-shadow-lg text-shadow-md">
          나방과 함께 새로운 학습 경험을 시작하세요
        </p>
        <div class="flex flex-col sm:flex-row gap-3 justify-center">
          <router-link 
            to="/signup"
            class="bg-white text-orange-500 px-6 py-2.5 rounded-xl font-semibold text-sm hover:bg-gray-50 transition-all duration-200 shadow-xl hover:shadow-2xl transform hover:scale-105 hover:-translate-y-1"
          >
            <span class="drop-shadow-md font-bold">무료로 시작하기</span>
          </router-link>
          <button 
            @click="handlePurchase"
            class="bg-transparent border-2 border-white text-white px-6 py-2.5 rounded-xl font-semibold text-sm hover:bg-white hover:text-orange-500 transition-all duration-200 shadow-xl hover:shadow-2xl transform hover:scale-105 hover:-translate-y-1"
          >
            <span class="drop-shadow-lg font-bold">기기 구매하기</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const featuresSection = ref(null)

const handlePurchase = () => {
  console.log('구매 버튼 클릭됨')
}

const scrollToFeatures = () => {
  featuresSection.value?.scrollIntoView({ behavior: 'smooth' })
}
</script>

<style scoped>
@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}

.animate-float {
  animation: float 3s ease-in-out infinite;
}

/* Enhanced text shadows for better depth */
.text-shadow-sm {
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
}

.text-shadow-md {
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.text-shadow-lg {
  text-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
}

.text-shadow-xl {
  text-shadow: 0 6px 12px rgba(0, 0, 0, 0.4);
}

.text-shadow-2xl {
  text-shadow: 0 8px 16px rgba(0, 0, 0, 0.5);
}

/* Enhanced shadow for device */
.shadow-3xl {
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25), 0 0 0 1px rgba(255, 255, 255, 0.1);
}
</style>
