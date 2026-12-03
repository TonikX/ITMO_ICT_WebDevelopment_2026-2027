import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

import DashboardView from '@/views/DashboardView.vue'
import FlightsView from '@/views/FlightsView.vue'
import FleetView from '@/views/FleetView.vue'
import EmployeesView from '@/views/EmployeesView.vue'
import RoutesCrewsView from '@/views/RoutesCrewsView.vue'
import ProfileView from '@/views/ProfileView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'

const routes = [
  {
    path: '/',
    name: 'dashboard',
    component: DashboardView,
    meta: { title: 'Аналитика и отчёт' }
  },
  {
    path: '/flights',
    name: 'flights',
    component: FlightsView,
    meta: { title: 'Рейсы, посадки и допуски' }
  },
  {
    path: '/fleet',
    name: 'fleet',
    component: FleetView,
    meta: { title: 'Парк воздушных судов' }
  },
  {
    path: '/employees',
    name: 'employees',
    component: EmployeesView,
    meta: { title: 'Персонал и кадры' }
  },
  {
    path: '/routes-crews',
    name: 'routes-crews',
    component: RoutesCrewsView,
    meta: { title: 'Маршруты и экипажи' }
  },
  {
    path: '/profile',
    name: 'profile',
    component: ProfileView,
    meta: { requiresAuth: true, title: 'Профиль пользователя' }
  },
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { guestOnly: true, title: 'Вход в систему' }
  },
  {
    path: '/register',
    name: 'register',
    component: RegisterView,
    meta: { guestOnly: true, title: 'Регистрация' }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (auth.token && !auth.user) {
    await auth.fetchMe()
  }
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.guestOnly && auth.isAuthenticated) {
    return { name: 'dashboard' }
  }
  return true
})

export default router
