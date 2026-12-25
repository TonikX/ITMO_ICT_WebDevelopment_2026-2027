import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import ProfileView from '@/views/ProfileView.vue'
import ReferencesView from '@/views/ReferencesView.vue'
import RoomsView from '@/views/RoomsView.vue'
import ClientsView from '@/views/ClientsView.vue'
import StaysView from '@/views/StaysView.vue'
import EmployeesView from '@/views/EmployeesView.vue'
import SchedulesView from '@/views/SchedulesView.vue'
import ReportsView from '@/views/ReportsView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView, meta: { requiresAuth: true } },
  { path: '/stays', name: 'stays', component: StaysView, meta: { requiresAuth: true } },
  { path: '/rooms', name: 'rooms', component: RoomsView, meta: { requiresAuth: true } },
  { path: '/clients', name: 'clients', component: ClientsView, meta: { requiresAuth: true } },
  { path: '/employees', name: 'employees', component: EmployeesView, meta: { requiresAuth: true } },
  { path: '/schedules', name: 'schedules', component: SchedulesView, meta: { requiresAuth: true } },
  { path: '/reports', name: 'reports', component: ReportsView, meta: { requiresAuth: true } },
  { path: '/references', name: 'references', component: ReferencesView, meta: { requiresAuth: true } },
  { path: '/profile', name: 'profile', component: ProfileView, meta: { requiresAuth: true } },
  { path: '/login', name: 'login', component: LoginView, meta: { guestOnly: true } },
  { path: '/register', name: 'register', component: RegisterView, meta: { guestOnly: true } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const hasToken = Boolean(localStorage.getItem('auth_token'))
  if (to.meta.requiresAuth && !hasToken) return '/login'
  if (to.meta.guestOnly && hasToken) return '/'
})

export default router