import { createRouter, createWebHistory } from 'vue-router'
import { token } from './session'
import { resources } from './resources'
import AuthView from './views/AuthView.vue'
import ProfileView from './views/ProfileView.vue'
import RecordsView from './views/RecordsView.vue'
import AnalyticsView from './views/AnalyticsView.vue'
import PerformanceView from './views/PerformanceView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/school/teachers' },
    { path: '/login', name: 'login', component: AuthView, meta: { guest: true } },
    { path: '/register', name: 'register', component: AuthView, meta: { guest: true } },
    { path: '/profile', component: ProfileView, meta: { restricted: true } },
    {
      path: '/school/:resource',
      name: 'records',
      component: RecordsView,
      meta: { restricted: true },
    },
    { path: '/analytics', component: AnalyticsView, meta: { restricted: true } },
    { path: '/performance', component: PerformanceView, meta: { restricted: true } },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach(to => {
  if (to.name === 'records' && !Object.hasOwn(resources, to.params.resource)) return '/school/teachers'
  if (to.meta.guest && token.value) return '/'
  if (to.meta.restricted && !token.value) {
    return { name: 'login', query: { next: to.fullPath } }
  }
})

export default router
