import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  { path: '/', redirect: '/home' },
  { path: '/login', component: () => import('@/views/LoginView.vue'), meta: { public: true } },
  { path: '/register', component: () => import('@/views/RegisterView.vue'), meta: { public: true } },
  { path: '/home', component: () => import('@/views/HomeView.vue') },
  { path: '/flights', component: () => import('@/views/FlightsView.vue') },
  { path: '/aircrafts', component: () => import('@/views/AircraftView.vue') },
  { path: '/employees', component: () => import('@/views/EmployeesView.vue') },
  { path: '/crews', component: () => import('@/views/CrewsView.vue') },
  { path: '/reports', component: () => import('@/views/ReportsView.vue') },
  { path: '/profile', component: () => import('@/views/ProfileView.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (!to.meta.public && !auth.isAuthenticated) {
    return '/login'
  }
  if (to.meta.public && auth.isAuthenticated) {
    return '/home'
  }
})

export default router
