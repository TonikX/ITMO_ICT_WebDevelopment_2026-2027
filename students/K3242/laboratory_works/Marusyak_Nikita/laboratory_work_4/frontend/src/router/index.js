import Hello from '../components/Hello.vue'
import ReportsView from '../views/ReportsView.vue'
import AnalyticsView from '../views/AnalyticsView.vue'
import AgentContractsView from '../views/AgentContractsView.vue'
import CasesView from '../views/CasesView.vue'
import CollectiveDetailView from '../views/CollectiveDetailView.vue'
import ContractsView from '../views/ContractsView.vue'
import EmploymentView from '../views/EmploymentView.vue'
import DirectoryView from '../views/DirectoryView.vue'
import { createRouter, createWebHistory } from 'vue-router'
import { authToken } from '../services/auth'

import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import ProfileView from '../views/ProfileView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/hi', component: Hello },
    {
      path: '/reports',
      component: ReportsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/analytics',
      component: AnalyticsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/agents/:id/contracts',
      component: AgentContractsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/cases',
      component: CasesView,
      meta: { requiresAuth: true },
    },
    {
      path: '/collective-contracts/:id',
      component: CollectiveDetailView,
      meta: { requiresAuth: true },
    },
    {
      path: '/individual-contracts',
      component: ContractsView,
      props: { kind: 'individual' },
      meta: { requiresAuth: true },
    },
    {
      path: '/collective-contracts',
      component: ContractsView,
      props: { kind: 'collective' },
      meta: { requiresAuth: true },
    },
    {
      path: '/employment-contracts',
      component: EmploymentView,
      meta: { requiresAuth: true },
    },
    {
      path: '/agents',
      component: DirectoryView,
      props: { kind: 'agents' },
      meta: { requiresAuth: true },
    },
    {
      path: '/organizations',
      component: DirectoryView,
      props: { kind: 'organizations' },
      meta: { requiresAuth: true },
    },
    {
      path: '/persons',
      component: DirectoryView,
      props: { kind: 'persons' },
      meta: { requiresAuth: true },
    },
    {
      path: '/risk-categories',
      component: DirectoryView,
      props: { kind: 'risk-categories' },
      meta: { requiresAuth: true },
    },
    { path: '/', component: HomeView },
    { path: '/login', component: LoginView },
    { path: '/register', component: RegisterView },
    {
      path: '/profile',
      component: ProfileView,
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach(to => {
  if (to.meta.requiresAuth && !authToken.value) {
    return '/login'
  }
})

export default router
