import { createRouter, createWebHistory } from 'vue-router'
import { isAuthenticated } from '@/auth'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import ProfileView from '@/views/ProfileView.vue'
import RoomsView from '@/views/RoomsView.vue'
import ClientsView from '@/views/ClientsView.vue'
import EmployeesView from '@/views/EmployeesView.vue'
import StaysView from '@/views/StaysView.vue'
import CleaningView from '@/views/CleaningView.vue'
import ReportsView from '@/views/ReportsView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/rooms' },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
    { path: '/profile', name: 'profile', component: ProfileView },
    { path: '/rooms', name: 'rooms', component: RoomsView },
    { path: '/clients', name: 'clients', component: ClientsView },
    { path: '/employees', name: 'employees', component: EmployeesView },
    { path: '/stays', name: 'stays', component: StaysView },
    { path: '/cleaning', name: 'cleaning', component: CleaningView },
    { path: '/reports', name: 'reports', component: ReportsView }
  ]
})

router.beforeEach((to) => {
  if (!isAuthenticated.value && to.name !== 'login' && to.name !== 'register') {
    return { name: 'login' }
  }
})

export default router
