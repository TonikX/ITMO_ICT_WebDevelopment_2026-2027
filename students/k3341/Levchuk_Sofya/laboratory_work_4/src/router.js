import { createRouter, createWebHistory } from 'vue-router'
import { auth, loadUser } from './auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: () => import('./views/AuthView.vue'), meta: { public: true } },
    { path: '/register', component: () => import('./views/AuthView.vue'), meta: { public: true } },
    { path: '/', redirect: '/contracts' },
    { path: '/contracts', component: () => import('./views/ContractsView.vue') },
    { path: '/contracts/:id', component: () => import('./views/ContractDetailView.vue') },
    { path: '/clients', component: () => import('./views/ClientsView.vue') },
    { path: '/organizations/:id', component: () => import('./views/ClientDetailView.vue'), props: { kind: 'organizations' } },
    { path: '/individuals/:id', component: () => import('./views/ClientDetailView.vue'), props: { kind: 'individuals' } },
    { path: '/agents', component: () => import('./views/AgentsView.vue') },
    { path: '/agents/:id', component: () => import('./views/AgentDetailView.vue') },
    { path: '/insurance-cases', component: () => import('./views/CasesView.vue') },
    { path: '/reports', component: () => import('./views/ReportsView.vue') },
    { path: '/profile', component: () => import('./views/ProfileView.vue') },
    { path: '/:pathMatch(.*)*', component: () => import('./views/NotFoundView.vue') },
  ],
})

router.beforeEach(async (to) => {
  if (to.meta.public) return true
  if (!sessionStorage.getItem('insurance_token')) return '/login'
  if (!auth.user) {
    try {
      await loadUser()
    } catch (error) {
      if (error.response?.status === 401) return '/login'
    }
  }
  return true
})

window.addEventListener('auth-expired', () => {
  auth.user = null
  router.replace('/login')
})

export default router
