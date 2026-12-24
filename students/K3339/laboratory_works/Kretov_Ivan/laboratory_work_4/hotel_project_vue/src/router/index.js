import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/views/Home.vue'
import Auth from '@/views/Auth.vue'
import Profile from '@/views/Profile.vue'
import Rooms from '@/views/Rooms.vue'
import RoomDetails from '@/views/RoomDetails.vue'
import Stays from '@/views/Stays.vue'
import Guests from '@/views/Guests.vue'
import Reports from '@/views/Reports.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: Home },
    { path: '/login', component: Auth },
    { path: '/register', component: Auth, props: { register: true } },
    { path: '/profile', component: Profile },
    { path: '/rooms', component: Rooms },
    { path: '/rooms/:id', component: RoomDetails },
    { path: '/stays', component: Stays },
    { path: '/guests', component: Guests },
    { path: '/reports', component: Reports },
    { path: '/:pathMatch(.*)*', redirect: '/' }
  ]
})

router.beforeEach(to => {
  if (['/profile', '/stays', '/guests', '/reports'].includes(to.path) && !localStorage.getItem('token')) {
    return { path: '/login', query: { next: to.fullPath } }
  }
})

export default router
