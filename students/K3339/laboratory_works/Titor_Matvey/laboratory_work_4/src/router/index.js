import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/login', name: 'login', component: () => import('../views/LoginView.vue') },
    { path: '/register', name: 'register', component: () => import('../views/RegisterView.vue') },
    { path: '/profile', name: 'profile', component: () => import('../views/ProfileView.vue'), meta: { auth: true } },
    { path: '/vacancies', name: 'vacancies', component: () => import('../views/VacanciesView.vue') },
    { path: '/applicants', name: 'applicants', component: () => import('../views/ApplicantsView.vue'), meta: { auth: true } },
    { path: '/matching', name: 'matching', component: () => import('../views/MatchingView.vue'), meta: { auth: true } },
    { path: '/benefits', name: 'benefits', component: () => import('../views/BenefitsView.vue'), meta: { auth: true } },
    { path: '/courses', name: 'courses', component: () => import('../views/CoursesView.vue'), meta: { auth: true } },
    { path: '/reports', name: 'reports', component: () => import('../views/ReportsView.vue'), meta: { auth: true } },
  ],
})

router.beforeEach((to) => {
  const logged = !!localStorage.getItem('token')
  if (to.meta.auth && !logged) {
    return { name: 'login' }
  }
})

export default router
