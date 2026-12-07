import { createRouter, createWebHistory } from 'vue-router'
import { token } from './api.js'
import AuthView from './views/AuthView.vue'
import AnimalsView from './views/AnimalsView.vue'
import AnimalView from './views/AnimalView.vue'
import CatalogView from './views/CatalogView.vue'
import LeasesView from './views/LeasesView.vue'
import ReportsView from './views/ReportsView.vue'
import ProfileView from './views/ProfileView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/animals' },
    { path: '/login', component: AuthView, meta: { guest: true } },
    { path: '/register', component: AuthView, meta: { guest: true }, props: { register: true } },
    { path: '/animals', component: AnimalsView },
    { path: '/animals/:id(\\d+)', component: AnimalView, props: true },
    { path: '/catalog/:resource?', component: CatalogView, props: true },
    { path: '/leases', component: LeasesView },
    { path: '/reports', component: ReportsView },
    { path: '/profile', component: ProfileView },
    { path: '/:pathMatch(.*)*', redirect: '/animals' },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach(to => {
  if (!to.meta.guest && !token.value) return '/login'
  if (to.meta.guest && token.value) return '/animals'
})

export default router
