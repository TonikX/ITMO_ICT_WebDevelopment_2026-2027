import { createRouter, createWebHistory } from 'vue-router'
import AppLayout from '../layouts/AppLayout.vue'
import AuthLayout from '../layouts/AuthLayout.vue'
import LoginPage from '../pages/LoginPage.vue'
import RegisterPage from '../pages/RegisterPage.vue'
import DriversPage from '../pages/DriversPage.vue'
import BusesPage from '../pages/BusesPage.vue'
import RoutesPage from '../pages/RoutesPage.vue'
import ShiftsPage from '../pages/ShiftsPage.vue'
import AssignmentsPage from '../pages/AssignmentsPage.vue'
import NotOnLinePage from '../pages/NotOnLinePage.vue'
import ReportsPage from '../pages/ReportsPage.vue'
import AccountPage from '../pages/AccountPage.vue'
import { useAuthStore } from '../stores/auth.js'

const routes = [
  {
    path: '/',
    component: AppLayout,
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: '/drivers' },
      { path: 'drivers', component: DriversPage, meta: { title: 'Водители' } },
      { path: 'buses', component: BusesPage, meta: { title: 'Автобусы' } },
      { path: 'routes', component: RoutesPage, meta: { title: 'Маршруты' } },
      { path: 'work/shifts', component: ShiftsPage, meta: { title: 'Рабочие смены' } },
      { path: 'work/assignments', component: AssignmentsPage, meta: { title: 'Закрепления и история' } },
      { path: 'work/not-on-line', component: NotOnLinePage, meta: { title: 'Невыходы на линию' } },
      { path: 'reports', component: ReportsPage, meta: { title: 'Отчётность и статистика' } },
      { path: 'account', component: AccountPage, meta: { title: 'Личный кабинет' } },
    ],
  },
  {
    path: '/',
    component: AuthLayout,
    meta: { guestOnly: true },
    children: [
      { path: 'login', component: LoginPage, meta: { title: 'Вход в систему' } },
      { path: 'register', component: RegisterPage, meta: { title: 'Регистрация' } },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async function checkAccess(to) {
  const auth = useAuthStore()

  if (auth.token && !auth.isAuthenticated && !auth.restoreError) {
    await auth.restoreSession()
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return '/login'
  }

  if (to.meta.guestOnly && auth.isAuthenticated) {
    return '/drivers'
  }
})

router.afterEach(function updateDocumentTitle(to) {
  if (to.meta.title) {
    document.title = `${to.meta.title} - Автобусный парк`
  }
})

export default router
