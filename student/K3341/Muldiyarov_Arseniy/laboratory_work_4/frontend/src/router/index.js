import { createRouter, createWebHistory } from 'vue-router'
import { auth, restoreAuth } from '../auth'
import Catalog from '../views/Catalog.vue'
import GameDetail from '../views/GameDetail.vue'
import Studio from '../views/Studio.vue'
import Login from '../views/Login.vue'
import Library from '../views/Library.vue'
import Stats from '../views/Stats.vue'
import Profile from '../views/Profile.vue'
import Admin from '../views/Admin.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'catalog', component: Catalog },
    { path: '/games/:id', name: 'game', component: GameDetail, props: true },
    { path: '/studios/:id', name: 'studio', component: Studio, props: true },
    { path: '/login', name: 'login', component: Login, props: { register: false } },
    { path: '/register', name: 'register', component: Login, props: { register: true } },
    { path: '/library', component: Library, meta: { auth: true } },
    { path: '/stats', component: Stats },
    { path: '/profile', component: Profile, meta: { auth: true } },
    { path: '/manage', component: Admin, meta: { auth: true, staff: true } },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})
router.beforeEach(async to => {
  await restoreAuth()
  if (to.meta.auth && !auth.user) return { name: 'login', query: { next: to.fullPath } }
  if (to.meta.staff && !auth.user?.is_staff) return { name: 'catalog' }
  if (auth.user && ['login', 'register'].includes(to.name)) return { name: 'catalog' }
})
export default router
