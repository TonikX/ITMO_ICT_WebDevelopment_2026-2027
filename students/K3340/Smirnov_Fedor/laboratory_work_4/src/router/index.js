import { createRouter, createWebHistory } from 'vue-router'
import Auth from '@/views/Auth.vue'
import Profile from '@/views/Profile.vue'
import Shifts from '@/views/Shifts.vue'
import Drivers from '@/views/Drivers.vue'
import Buses from '@/views/Buses.vue'
import Routes from '@/views/Routes.vue'
import References from '@/views/References.vue'
import Report from '@/views/Report.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/shifts' },
    { path: '/login', component: Auth, meta: { public: true } },
    { path: '/register', component: Auth, meta: { public: true }, props: { register: true } },
    { path: '/profile', component: Profile },
    { path: '/shifts', component: Shifts },
    { path: '/drivers', component: Drivers },
    { path: '/buses', component: Buses },
    { path: '/routes', component: Routes },
    { path: '/references', component: References },
    { path: '/report', component: Report }
  ]
})

router.beforeEach(to => {
  if (!sessionStorage.getItem('fleetToken')) return to.meta.public || '/login'
  if (to.meta.public) return '/shifts'
})

export default router
