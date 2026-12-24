import { createRouter, createWebHistory } from 'vue-router'
import { user, currentUser, message, errorText } from './api.js'
import Auth from './views/Auth.vue'
import Ascents from './views/Ascents.vue'

const Directory = () => import('./views/Directory.vue')

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    { path: '/login', component: Auth, meta: { guest: true } },
    { path: '/register', component: Auth, meta: { guest: true } },
    { path: '/profile', component: () => import('./views/Profile.vue') },
    { path: '/ascents', component: Ascents },
    { path: '/ascents/:id(\\d+)', component: () => import('./views/Ascent.vue') },
    { path: '/mountains', component: Directory },
    { path: '/clubs', component: Directory, meta: { staff: true } },
    { path: '/sections', component: Directory, meta: { staff: true } },
    { path: '/climbers', component: Directory, meta: { staff: true } },
    { path: '/stats', component: () => import('./views/Stats.vue') },
    { path: '/:pathMatch(.*)*', redirect: '/ascents' }
  ]
})

router.beforeEach(async to => {
  if (!user.value && sessionStorage.getItem('clubToken')) {
    try {
      await currentUser()
    } catch (error) {
      message.value ||= errorText(error)
    }
  }
  if (!user.value) return to.meta.guest || '/login'
  if (to.meta.guest || (to.meta.staff && !user.value.is_staff)) return '/ascents'
})

export default router
