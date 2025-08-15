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

// 로그인 상태 체크 함수
const isLoggedIn = () => {
  const savedLoginState = localStorage.getItem("isLoggedIn")
  const accessToken = localStorage.getItem("accessToken")

  // 로그인 상태와 토큰이 모두 있어야 로그인된 것으로 판단
  return savedLoginState === "true" && !!accessToken
}

/*
// 네비게이션 가드 - 페이지 이동 전에 인증 확인
router.beforeEach((to, from, next) => {
  // 페이지 제목 설정
  document.title = to.meta.title || "나방"

  // 인증이 필요한 페이지인지 확인
  if (to.meta.requiresAuth) {
    if (isLoggedIn()) {
      // 로그인되어 있으면 정상 진행
      console.log(`✅ 인증된 사용자의 페이지 접근: ${to.path}`)
      next()
    } else {
      // 로그인되어 있지 않으면 로그인 페이지로 리디렉션
      console.log(`🔒 인증이 필요한 페이지 접근 차단: ${to.path}`)
      next({
        name: "Login",
        query: { redirect: to.fullPath } // 로그인 후 원래 페이지로 돌아갈 수 있도록 경로 저장
      })
    }
  } else {
    // 인증이 필요하지 않은 페이지는 바로 진행
    next()
  }
})
*/

export default router
