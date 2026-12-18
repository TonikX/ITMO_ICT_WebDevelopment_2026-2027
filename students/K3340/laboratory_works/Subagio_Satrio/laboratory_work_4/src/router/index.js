import { createRouter, createWebHistory } from 'vue-router'

import { auth } from '@/auth'
import AnalyticsView from '@/views/AnalyticsView.vue'
import ClientListView from '@/views/ClientListView.vue'
import CompletedWorksView from '@/views/CompletedWorksView.vue'
import DirectoriesView from '@/views/DirectoriesView.vue'
import ExecutorListView from '@/views/ExecutorListView.vue'
import HomeView from '@/views/HomeView.vue'
import LoginView from '@/views/LoginView.vue'
import OrderDetailView from '@/views/OrderDetailView.vue'
import OrderListView from '@/views/OrderListView.vue'
import PaymentListView from '@/views/PaymentListView.vue'
import ProfileView from '@/views/ProfileView.vue'
import RegisterView from '@/views/RegisterView.vue'
import ReportView from '@/views/ReportView.vue'
import ServiceDetailView from '@/views/ServiceDetailView.vue'
import ServiceListView from '@/views/ServiceListView.vue'

const routes = [
  { path: '/', component: HomeView },
  { path: '/login', component: LoginView },
  { path: '/register', component: RegisterView },
  { path: '/profile', component: ProfileView, meta: { requiresAuth: true } },
  { path: '/services', component: ServiceListView },
  { path: '/services/:id', component: ServiceDetailView },
  { path: '/directories', component: DirectoriesView },
  { path: '/clients', component: ClientListView },
  { path: '/executors', component: ExecutorListView },
  { path: '/orders', component: OrderListView },
  { path: '/orders/:id', component: OrderDetailView },
  { path: '/payments', component: PaymentListView },
  { path: '/completed-works', component: CompletedWorksView },
  { path: '/analytics', component: AnalyticsView },
  { path: '/reports', component: ReportView },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !auth.token) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  return true
})

export default router
