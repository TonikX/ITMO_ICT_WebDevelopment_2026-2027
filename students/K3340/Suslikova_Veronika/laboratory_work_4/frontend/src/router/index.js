import { createRouter, createWebHistory } from 'vue-router'
import { api, session, clear } from '@/api'
import Login from '@/views/Login.vue'
import Account from '@/views/Account.vue'
import Employees from '@/views/Employees.vue'
import Work from '@/views/Work.vue'
import Accounts from '@/views/Accounts.vue'

const router = createRouter({ history: createWebHistory(), routes: [
  { path: '/login', component: Login },
  { path: '/', component: Account },
  { path: '/employees', component: Employees, meta: { staff: true } },
  { path: '/projects', component: Work, props: { kind: 'projects' } },
  { path: '/tasks', component: Work, props: { kind: 'tasks' } },
  { path: '/accounts', component: Accounts, meta: { admin: true } }
] })

router.beforeEach(async to => {
  if (to.path === '/login') return
  if (!localStorage.getItem('token')) return '/login'
  try { session.me ??= (await api.get('/api/me/')).data } catch { clear(); return '/login' }
  const { is_admin, managed_department } = session.me
  if (to.meta.admin && !is_admin) return '/'
  if (to.meta.staff && !is_admin && !managed_department) return '/'
})
export default router
