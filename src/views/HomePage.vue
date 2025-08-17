<template>
  <div class="min-h-screen bg-gradient-to-b from-purple-50 via-violet-100 to-violet-200">
    <!-- Hero Section -->
    <div class="relative overflow-hidden h-screen flex items-center" ref="heroSection">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 w-full">
        <div class="grid lg:grid-cols-2 gap-12 items-center">
          <!-- Left Content -->
          <div class="text-left">
            <div class="flex justify-center mb-6">
              <h1 class="text-3xl md:text-5xl font-black text-gray-700 leading-tight tracking-tighter">
                <span class="relative text-indigo-600">
                  나
                  <span class="absolute -top-3 left-1/3 transform -translate-x-1/2 text-black text-sm">•</span>
                </span><span class="text-gray-700">만의 공부</span>
                <span class="relative text-purple-600">
                  방
                  <span class="absolute -top-3 left-1/2 transform -translate-x-1/2 text-black text-sm">•</span>
                </span><span class="text-gray-700">법</span>
              </h1>
            </div>

            <div class="flex justify-center mb-8">
              <h2 class="text-4xl md:text-7xl font-black leading-tight">
                <span
                  class="bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent animate-float">
                  나방
                </span>
              </h2>
            </div>

            <p class="text-xl md:text-2xl text-slate-600 mb-12 leading-relaxed whitespace-nowrap">
              당신의 집중과 환경을 분석해 최적의 학습 방법을 찾아드립니다.
            </p>

            <!-- CTA Buttons -->
            <div class="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <router-link to="/login"
                class="group relative px-9 py-4 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-2xl font-bold text-lg transition-all duration-300 hover:shadow-2xl hover:shadow-indigo-500/25 hover:-translate-y-1">
                <span class="relative z-10">지금 시작하기</span>
                <div
                  class="absolute inset-0 bg-gradient-to-r from-indigo-700 to-purple-700 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                </div>
              </router-link>
              <button @click="scrollToFeatures"
                class="px-10 py-4 bg-white/80 backdrop-blur-sm text-slate-700 rounded-2xl font-bold text-lg border border-slate-200 hover:bg-white hover:shadow-xl hover:-translate-y-1 transition-all duration-300">
                더 알아보기
              </button>
            </div>
          </div>

          <!-- Right Image Slider -->
          <div class="relative flex items-center justify-center lg:justify-end overflow-visible">
            <div class="relative w-full max-w-4xl px-4 overflow-visible">
              <!-- Image Container -->
              <div class="relative overflow-visible rounded-2xl shadow-2xl">
                <!-- Images -->
                <div class="relative">
                  <div v-for="(slide, index) in slides" :key="index" class="transition-opacity duration-500 ease-in-out"
                    :class="{ 'opacity-100': currentSlide === index, 'opacity-0 absolute top-0 left-0': currentSlide !== index }">
                    <img :src="slide.image" :alt="slide.alt"
                      class="w-full h-auto object-contain rounded-2xl transition-transform duration-300 hover:scale-125 cursor-pointer relative z-10 hover:z-50 block transform-gpu" />
                  </div>
                </div>
              </div>

              <!-- Dot Navigation -->
              <div
                class="flex justify-center mt-8 space-x-3 relative z-50 bg-white/10 backdrop-blur-sm rounded-full px-4 py-4">
                <button v-for="(slide, index) in slides" :key="index" @click="currentSlide = index"
                  class="w-4 h-4 rounded-full transition-all duration-300 relative z-50 p-2"
                  :class="currentSlide === index ? 'bg-indigo-600 scale-125' : 'bg-gray-300 hover:bg-gray-400'"
                  style="min-width: 16px; min-height: 16px;"></button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Device Showcase -->
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-40 pb-20 transition-all duration-3000 ease-out"
      ref="featuresSection">
      <div class="bg-white/60 backdrop-blur-sm rounded-3xl shadow-2xl border border-white/20 overflow-hidden">
        <div class="grid lg:grid-cols-2 gap-0">
          <!-- Content -->
          <div class="p-12 lg:p-16">
            <div
              class="inline-flex items-center px-4 py-2 bg-gradient-to-r from-indigo-100 to-purple-100 rounded-full text-indigo-700 font-semibold text-sm mb-6">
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
                <div
                  class="w-12 h-12 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center">
                  <span class="text-white text-xl">📱</span>
                </div>
                <div>
                  <h4 class="font-bold text-slate-800">스마트폰 격리</h4>
                  <p class="text-slate-600 text-sm">공부 시간 동안 완전 차단</p>
                </div>
              </div>

              <div class="flex items-center space-x-4 p-4 bg-slate-50 rounded-xl">
                <div
                  class="w-12 h-12 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-xl flex items-center justify-center">
                  <span class="text-white text-xl">🌡️</span>
                </div>
                <div>
                  <h4 class="font-bold text-slate-800">환경 모니터링</h4>
                  <p class="text-slate-600 text-sm">온도, 습도, 조도, CO2 실시간 측정</p>
                </div>
              </div>

              <div class="flex items-center space-x-4 p-4 bg-slate-50 rounded-xl">
                <div
                  class="w-12 h-12 bg-gradient-to-br from-purple-500 to-pink-600 rounded-xl flex items-center justify-center">
                  <span class="text-white text-xl">🧠</span>
                </div>
                <div>
                  <h4 class="font-bold text-slate-800">AI 집중도 분석</h4>
                  <p class="text-slate-600 text-sm">실시간 학습 집중도 측정 및 분석</p>
                </div>
              </div>
            </div>

            <button @click="handlePurchase"
              class="w-full bg-gradient-to-r from-slate-800 to-slate-900 text-white py-4 px-8 rounded-2xl font-bold text-lg hover:shadow-2xl hover:shadow-slate-500/25 transition-all duration-300 hover:-translate-y-1">
              🛒 기기 구매하기
            </button>
          </div>

          <!-- Visual -->
          <div
            class="relative bg-gradient-to-br from-indigo-500 via-purple-600 to-pink-500 p-12 lg:p-16 flex items-center justify-center">
            <div class="relative">
              <!-- Main Device -->
              <div class="w-80 h-80 flex items-center justify-center relative">
                <img src="/images/gochi-image.png" alt="나방 IoT Device" class="w-full h-full object-contain" />

                <!-- Sensor Data -->
                <div class="absolute -bottom-8 left-1/2 transform -translate-x-1/2 flex space-x-2">
                  <div class="backdrop-blur-sm px-3 py-1 rounded-full text-xs font-semibold text-white">
                    🌡️ 22°C
                  </div>
                  <div class="backdrop-blur-sm px-3 py-1 rounded-full text-xs font-semibold text-white">
                    💧 45%
                  </div>
                  <div class="backdrop-blur-sm px-3 py-1 rounded-full text-xs font-semibold text-white">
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
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20" ref="whySection">
      <div class="text-center mb-16">
        <h2 class="text-4xl font-black text-slate-800 mb-4">
          왜 <span class="bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">나방</span>인가요?
        </h2>
        <p class="text-xl text-slate-600 max-w-3xl mx-auto">
          단순한 시간 측정을 넘어, AI 기반 학습 패턴 분석으로 진정한 학습 효율을 제공합니다
        </p>
      </div>

      <div class="grid md:grid-cols-3 gap-8">
        <div
          class="group bg-white/60 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:shadow-2xl hover:shadow-indigo-500/10 transition-all duration-300 hover:-translate-y-2">
          <div
            class="w-16 h-16 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-2xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform duration-300">
            <span class="text-2xl text-white">📊</span>
          </div>
          <h3 class="text-xl font-bold text-slate-800 mb-4 text-center">정밀한 학습 분석</h3>
          <p class="text-slate-600 text-center leading-relaxed">
            환경 데이터와 집중도를 종합하여 순수 공부시간을 정확히 측정하고 개인별 최적 학습 패턴을 제시합니다.
          </p>
        </div>

        <div
          class="group bg-white/60 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:shadow-2xl hover:shadow-purple-500/10 transition-all duration-300 hover:-translate-y-2">
          <div
            class="w-16 h-16 bg-gradient-to-br from-purple-500 to-pink-600 rounded-2xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform duration-300">
            <span class="text-2xl text-white">🤖</span>
          </div>
          <h3 class="text-xl font-bold text-slate-800 mb-4 text-center">AI 학습 코치</h3>
          <p class="text-slate-600 text-center leading-relaxed">
            머신러닝 기반 개인 맞춤형 학습 가이드와 집중력 향상을 위한 실시간 피드백을 제공합니다.
          </p>
        </div>

        <div
          class="group bg-white/60 backdrop-blur-sm rounded-2xl p-8 border border-white/20 hover:shadow-2xl hover:shadow-emerald-500/10 transition-all duration-300 hover:-translate-y-2">
          <div
            class="w-16 h-16 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-2xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform duration-300">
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
    <div class="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-14">
      <div
        class="relative bg-gradient-to-r from-slate-900 via-indigo-900 to-purple-900 rounded-3xl p-12 text-center overflow-hidden">
        <div class="relative z-10">
          <h2 class="text-4xl font-black text-white mb-6">
            지금 바로 시작하세요
          </h2>
          <p class="text-xl text-slate-300 mb-8 max-w-2xl mx-auto">
            나방과 함께 효율적인 학습 습관을 만들고, 진정한 학습 성과를 경험해보세요
          </p>

          <div class="flex flex-col sm:flex-row gap-4 justify-center">
            <router-link to="/signup"
              class="bg-white text-slate-900 px-8 py-4 rounded-2xl font-bold text-lg hover:bg-slate-100 transition-all duration-300 hover:shadow-2xl hover:-translate-y-1">
              무료 회원가입
            </router-link>
            <router-link to="/login"
              class="bg-transparent border-2 border-white/30 text-white px-8 py-4 rounded-2xl font-bold text-lg hover:bg-white/10 hover:border-white/50 transition-all duration-300">
              로그인
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const featuresSection = ref(null)
const heroSection = ref(null)
const whySection = ref(null)
const isScrolling = ref(false)
const lastScrollTop = ref(0)
const scrollHistory = ref([])
const lastDirectionTime = ref(0)
const userScrollTimeout = ref(null)
const isUserScrolling = ref(false)

// Image Slider
const currentSlide = ref(0)
const slides = ref([
  { id: 1, image: '/images/example.png', alt: '나방 대시보드 예시' },
  { id: 2, image: '/images/video-example.png', alt: '나방 스터디 비디오 예시' }
])

// Auto slide functionality - DISABLED
// 자동 슬라이드 기능 완전 비활성화

const handlePurchase = () => {
  // 구매 버튼 클릭 시 아무 동작 안함 (요청사항)
  console.log('구매 버튼 클릭됨')
}

const scrollToFeatures = () => {
  featuresSection.value?.scrollIntoView({ behavior: 'smooth' })
}

// 부드러운 스크롤 애니메이션 함수
const smoothScrollTo = (targetY, duration = 800) => {
  const startY = window.pageYOffset
  const distance = targetY - startY
  const startTime = performance.now()

  // 더 자연스러운 ease-out 애니메이션
  const easeOutQuart = (t) => {
    return 1 - (--t) * t * t * t
  }

  const animateScroll = (currentTime) => {
    const timeElapsed = currentTime - startTime
    const progress = Math.min(timeElapsed / duration, 1)
    const easedProgress = easeOutQuart(progress)

    window.scrollTo(0, startY + distance * easedProgress)

    if (progress < 1) {
      requestAnimationFrame(animateScroll)
    } else {
      // 애니메이션 완료 후 약간의 딜레이를 두고 플래그 리셋
      setTimeout(() => {
        isScrolling.value = false
      }, 100)
    }
  }

  requestAnimationFrame(animateScroll)
}

// 자동 스크롤 함수
const handleAutoScroll = () => {
  if (isScrolling.value || isUserScrolling.value) return

  const scrollTop = window.pageYOffset || document.documentElement.scrollTop
  const windowHeight = window.innerHeight
  const currentTime = Date.now()

  // 사용자가 수동으로 스크롤하는 중인지 감지
  if (userScrollTimeout.value) {
    clearTimeout(userScrollTimeout.value)
  }

  isUserScrolling.value = true
  userScrollTimeout.value = setTimeout(() => {
    isUserScrolling.value = false
  }, 500) // 500ms 후에 자동 스크롤 재개

  // 스크롤 방향 감지 (최소 50px 이상 움직임만 인정하여 민감도 낮춤)
  const scrollDiff = scrollTop - lastScrollTop.value
  let currentDirection = null

  if (Math.abs(scrollDiff) >= 50) {
    currentDirection = scrollDiff > 0 ? 'down' : 'up'

    // 스크롤 히스토리에 추가 (최근 3개만 유지)
    scrollHistory.value.push({
      direction: currentDirection,
      time: currentTime
    })

    if (scrollHistory.value.length > 3) {
      scrollHistory.value.shift()
    }

    lastScrollTop.value = scrollTop
  }

  // 최근 300ms 동안의 일관된 방향 확인 (시간을 늘려서 안정성 향상)
  const recentHistory = scrollHistory.value.filter(item => currentTime - item.time < 300)
  const consistentDirection = recentHistory.length >= 2 &&
    recentHistory.every(item => item.direction === currentDirection) ? currentDirection : null

  // 일관된 방향이 감지되지 않으면 자동 스크롤 실행하지 않음
  if (!consistentDirection) return

  const isScrollingDown = consistentDirection === 'down'
  const isScrollingUp = consistentDirection === 'up'

  // 각 섹션의 위치 계산
  const deviceSection = featuresSection.value
  const deviceSectionTop = deviceSection ? deviceSection.offsetTop : 0
  const whySectionElement = whySection.value
  const whySectionTop = whySectionElement ? whySectionElement.offsetTop : 0

  // Hero Section에서 아래로 스크롤을 충분히 내렸을 때만 자동으로 Device Showcase로 이동
  if (isScrollingDown && scrollTop > windowHeight * 0.3 && scrollTop < windowHeight * 0.8) {
    isScrolling.value = true

    if (deviceSection) {
      const targetY = deviceSection.offsetTop
      smoothScrollTo(targetY, 800) // 0.8초로 단축
    }
  }

  // Device Showcase 영역에서 위로 스크롤하면 자동으로 Hero Section으로 이동
  else if (isScrollingUp && scrollTop > deviceSectionTop - windowHeight * 0.5 && scrollTop < deviceSectionTop + windowHeight * 0.3) {
    isScrolling.value = true

    const heroElement = heroSection.value
    if (heroElement) {
      smoothScrollTo(0, 800) // Hero Section 맨 위로 0.8초 동안 부드럽게 스크롤
    }
  }

  // Device Showcase 영역에서 아래로 스크롤하면 자동으로 Features Section으로 이동
  else if (isScrollingDown && scrollTop > deviceSectionTop + windowHeight * 0.5 && scrollTop < whySectionTop - windowHeight * 0.2) {
    isScrolling.value = true

    if (whySectionElement) {
      const targetY = whySectionElement.offsetTop
      smoothScrollTo(targetY, 800) // 0.8초 동안 부드럽게 스크롤
    }
  }

  // Features Section 영역에서 위로 스크롤하면 자동으로 Device Showcase로 이동
  else if (isScrollingUp && scrollTop > whySectionTop - windowHeight * 0.3 && scrollTop < whySectionTop + windowHeight * 0.5) {
    isScrolling.value = true

    if (deviceSection) {
      const targetY = deviceSection.offsetTop
      smoothScrollTo(targetY, 800) // 0.8초 동안 부드럽게 스크롤
    }
  }
}

onMounted(() => {
  window.addEventListener('scroll', handleAutoScroll)
  // 자동 슬라이드 제거 - 수동으로만 변경
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleAutoScroll)

  // 타이머 정리
  if (userScrollTimeout.value) {
    clearTimeout(userScrollTimeout.value)
  }

  // 자동 슬라이드 정리 코드 제거
})

</script>

<style scoped>
@keyframes float {

  0%,
  100% {
    transform: translateY(0px);
  }

  50% {
    transform: translateY(-6px);
  }
}

.animate-float {
  animation: float 2s ease-in-out infinite;
  display: inline-block;
  text-shadow:
    0 2px 4px rgba(79, 70, 229, 0.3),
    0 4px 8px rgba(67, 56, 202, 0.2),
    0 8px 16px rgba(0, 0, 0, 0.1);
}
</style>

<style>
html {
  scroll-behavior: smooth;
}
</style>
