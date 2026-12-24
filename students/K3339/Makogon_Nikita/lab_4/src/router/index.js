import { createRouter, createWebHistory } from 'vue-router'
import { getToken } from '../api/client'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import HomeView from '../views/HomeView.vue'
import ProfileView from '../views/ProfileView.vue'
import RoomsView from '../views/RoomsView.vue'
import ClientsView from '../views/ClientsView.vue'
import StaysView from '../views/StaysView.vue'
import StaffView from '../views/StaffView.vue'
import ScheduleView from '../views/ScheduleView.vue'
import AnalyticsView from '../views/AnalyticsView.vue'

const routes = [
  { path: '/login', name: 'login', component: LoginView, meta: { guestOnly: true } },
  { path: '/register', name: 'register', component: RegisterView, meta: { guestOnly: true } },
  { path: '/', name: 'home', component: HomeView, meta: { requiresAuth: true } },
  { path: '/profile', name: 'profile', component: ProfileView, meta: { requiresAuth: true } },
  { path: '/rooms', name: 'rooms', component: RoomsView, meta: { requiresAuth: true } },
  { path: '/clients', name: 'clients', component: ClientsView, meta: { requiresAuth: true } },
  { path: '/stays', name: 'stays', component: StaysView, meta: { requiresAuth: true } },
  { path: '/staff', name: 'staff', component: StaffView, meta: { requiresAuth: true } },
  { path: '/schedule', name: 'schedule', component: ScheduleView, meta: { requiresAuth: true } },
  { path: '/analytics', name: 'analytics', component: AnalyticsView, meta: { requiresAuth: true } },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const hasToken = Boolean(getToken())
  if (to.meta.requiresAuth && !hasToken) {
    return { name: 'login' }
  }
  if (to.meta.guestOnly && hasToken) {
    return { name: 'home' }
  }
  return true
})

export default router