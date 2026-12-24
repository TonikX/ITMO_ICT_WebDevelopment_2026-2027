import { createRouter, createWebHistory } from 'vue-router'
import { AUTH_TOKEN_KEY, setUnauthorizedHandler } from '@/api/http'
import { clearSession } from '@/composables/useAuth'

function hasToken(): boolean {
  return Boolean(localStorage.getItem(AUTH_TOKEN_KEY))
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: () => (hasToken() ? '/authors' : '/login') },
    { path: '/login', component: () => import('@/views/LoginView.vue'), meta: { guest: true } },
    {
      path: '/register',
      component: () => import('@/views/RegisterView.vue'),
      meta: { guest: true },
    },
    { path: '/profile', component: () => import('@/views/ProfileView.vue') },
    { path: '/authors', component: () => import('@/views/AuthorsView.vue') },
    { path: '/employees', component: () => import('@/views/EmployeesView.vue') },
    { path: '/contracts', component: () => import('@/views/ContractsView.vue') },
    { path: '/books', component: () => import('@/views/BooksView.vue') },
    { path: '/customers', component: () => import('@/views/CustomersView.vue') },
    { path: '/orders', component: () => import('@/views/OrdersView.vue') },
    {
      path: '/financial-transactions',
      component: () => import('@/views/FinancialTransactionsView.vue'),
    },
    { path: '/reports', component: () => import('@/views/ReportsView.vue') },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})
router.beforeEach((to) => {
  if (to.meta.guest) return hasToken() ? '/authors' : true
  return hasToken() ? true : '/login'
})
setUnauthorizedHandler(() => {
  clearSession()
  void router.replace({ path: '/login', query: { session: 'expired' } })
})

export default router
