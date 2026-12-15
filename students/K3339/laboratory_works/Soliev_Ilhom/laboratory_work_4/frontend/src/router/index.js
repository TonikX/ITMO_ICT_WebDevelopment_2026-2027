import { createRouter, createWebHistory } from 'vue-router'
import { auth } from '@/stores/auth'

const routes = [
  { path: '/', redirect: '/chickens' },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { public: true, title: 'Вход' },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/views/RegisterView.vue'),
    meta: { public: true, title: 'Регистрация' },
  },
  {
    path: '/profile',
    name: 'profile',
    component: () => import('@/views/ProfileView.vue'),
    meta: { title: 'Профиль' },
  },
  {
    path: '/workshops',
    name: 'workshops',
    component: () => import('@/views/WorkshopsView.vue'),
    meta: { title: 'Цехи и клетки' },
  },
  {
    path: '/chickens',
    name: 'chickens',
    component: () => import('@/views/ChickensView.vue'),
    meta: { title: 'Куры' },
  },
  {
    path: '/chickens/:id',
    name: 'chicken',
    component: () => import('@/views/ChickenDetailView.vue'),
    props: true,
    meta: { title: 'Карточка курицы' },
  },
  {
    path: '/daily',
    name: 'daily',
    component: () => import('@/views/DailyEggsView.vue'),
    meta: { title: 'Ежедневный учёт' },
  },
  {
    path: '/breeds',
    name: 'breeds',
    component: () => import('@/views/BreedsDietsView.vue'),
    meta: { title: 'Породы и рационы' },
  },
  {
    path: '/employees',
    name: 'employees',
    component: () => import('@/views/EmployeesView.vue'),
    meta: { title: 'Работники' },
  },
  {
    path: '/employees/:id',
    name: 'employee',
    component: () => import('@/views/EmployeeDetailView.vue'),
    props: true,
    meta: { title: 'Карточка работника' },
  },
  {
    path: '/analytics',
    name: 'analytics',
    component: () => import('@/views/AnalyticsView.vue'),
    meta: { title: 'Аналитика' },
  },
  {
    path: '/report',
    name: 'report',
    component: () => import('@/views/MonthlyReportView.vue'),
    meta: { title: 'Месячный отчёт' },
  },
  { path: '/:pathMatch(.*)*', redirect: '/chickens' },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

// Без токена открываются только вход и регистрация; после входа они не нужны.
router.beforeEach(async (to) => {
  if (!to.meta.public && !auth.isAuthenticated.value) {
    return { name: 'login', query: to.fullPath === '/' ? {} : { next: to.fullPath } }
  }
  if (to.meta.public && auth.isAuthenticated.value) {
    return { path: '/chickens' }
  }
  if (auth.isAuthenticated.value && !auth.state.user) {
    try {
      await auth.loadMe()
    } catch {
      auth.clearSession()
      return { name: 'login' }
    }
  }
  return true
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} — Птицефабрика` : 'Птицефабрика'
})

export default router
