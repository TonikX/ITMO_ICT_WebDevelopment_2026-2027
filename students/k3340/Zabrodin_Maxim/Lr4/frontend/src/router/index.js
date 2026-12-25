import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import ProfileView from '@/views/ProfileView.vue'
import ClientsView from '@/views/ClientsView.vue'
import CatalogView from '@/views/CatalogView.vue'
import ApplicationsView from '@/views/ApplicationsView.vue'
import ApplicationDetailView from '@/views/ApplicationDetailView.vue'
import PaymentsView from '@/views/PaymentsView.vue'
import ReportsView from '@/views/ReportsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/login', component: LoginView },
    { path: '/register', component: RegisterView },
    {
      path: '/profile',
      component: ProfileView,
      meta: { requiresAuth: true }
    },
    {
      path: '/clients',
      component: ClientsView,
      meta: { requiresAuth: true }
    },
    {
      path: '/catalog',
      component: CatalogView,
      meta: { requiresAuth: true }
    },
    {
      path: '/applications',
      component: ApplicationsView,
      meta: { requiresAuth: true }
    },
    {
      path: '/applications/:id',
      component: ApplicationDetailView,
      meta: { requiresAuth: true }
    },
    {
      path: '/payments',
      component: PaymentsView,
      meta: { requiresAuth: true }
    },
    {
      path: '/reports',
      component: ReportsView,
      meta: { requiresAuth: true }
    }
  ]
})

router.beforeEach(to => {
  if (to.meta.requiresAuth && !sessionStorage.getItem('token')) {
    return '/login'
  }
})

export default router