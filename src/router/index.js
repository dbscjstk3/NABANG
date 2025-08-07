import { createRouter, createWebHistory } from "vue-router"
import HomePage from "../views/HomePage.vue"
import LoginPage from "../views/LoginPage.vue"
import SignupPage from "../views/SignupPage.vue"
import StudyRoomPage from "../views/StudyRoomPage.vue"
import StudyPage from "../views/StudyPage.vue"
import StudyVideoPage from "../views/StudyVideoPage.vue"
import RankingPage from "../views/RankingPage.vue"

const routes = [
  {
    path: "/",
    name: "Home",
    component: HomePage,
    meta: { title: "나방 - IoT 학습 관리 시스템" },
  },
  {
    path: "/login",
    name: "Login",
    component: LoginPage,
    meta: { title: "로그인 - 나방" },
  },
  {
    path: "/signup",
    name: "Signup",
    component: SignupPage,
    meta: { title: "회원가입 - 나방" },
  },
  {
    path: "/study-room",
    name: "StudyRoom",
    component: StudyRoomPage,
    meta: {
      title: "내 공부방 - 나방",
      requiresAuth: true,
    },
  },
  {
    path: "/study",
    name: "Study",
    component: StudyPage,
    meta: {
      title: "스터디 - 나방",
      requiresAuth: true,
    },
  },
  {
    path: "/study/:id",
    name: "StudyVideo",
    component: StudyVideoPage,
    meta: {
      title: "스터디룸 - 나방",
      requiresAuth: true,
    },
    props: true,
  },
  {
    path: "/ranking",
    name: "Ranking",
    component: RankingPage,
    meta: {
      title: "랭킹 - 나방",
      requiresAuth: true,
    },
  },
  {
    path: "/:pathMatch(.*)*",
    name: "NotFound",
    redirect: "/",
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 로그인 상태 체크
const isLoggedIn = () => {
  const savedLoginState = localStorage.getItem("isLoggedIn")
  const accessToken = localStorage.getItem("accessToken")
  return savedLoginState === "true" && accessToken
}

// 네비게이션 가드
router.beforeEach((to, from, next) => {
  // 페이지 타이틀 설정
  document.title = to.meta.title || "나방"

  // 개발 편의를 위해 인증 가드 비활성화
  // 로그아웃 상태는 유지하되 모든 페이지 접근 허용
  // TODO: 실제 서비스 배포 시에는 아래 주석을 해제하고 활성화
  /*
  // 로그인이 필요한 페이지 체크
  if (to.meta.requiresAuth && !isLoggedIn()) {
    next("/login")
  } else {
    next()
  }
  */
  
  // 임시: 모든 페이지 접근 허용 (개발용)
  next()
})

export default router
