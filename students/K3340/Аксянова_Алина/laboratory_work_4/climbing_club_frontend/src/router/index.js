import { createRouter, createWebHistory } from 'vue-router'
import { token, user, loadUser } from '../api'

import Home from '@/views/Home.vue'
import Login from '@/views/Login.vue'
import Register from '@/views/Register.vue'
import Profile from '@/views/Profile.vue'
import Mountains from '@/views/Mountains.vue'
import Routes from '@/views/Routes.vue'
import Clubs from '@/views/Clubs.vue'
import Climbers from '@/views/Climbers.vue'
import Teams from '@/views/Teams.vue'
import Ascents from '@/views/Ascents.vue'
import Incidents from '@/views/Incidents.vue'
import Analytics from '@/views/Analytics.vue'
import Reports from '@/views/Reports.vue'

const routes = [
  {
    path: '/',
    component: Home
  },
  {
    path: '/login',
    component: Login,
    meta: { guestOnly: true }
  },
  {
    path: '/register',
    component: Register,
    meta: { guestOnly: true }
  },
  {
    path: '/profile',
    component: Profile,
    meta: { requiresAuth: true }
  },
  {
    path: '/mountains',
    component: Mountains,
    meta: { requiresAuth: true, adminOnly: true }
  },
  {
    path: '/routes',
    component: Routes,
    meta: { requiresAuth: true, adminOnly: true }
  },
  {
    path: '/clubs',
    component: Clubs,
    meta: { requiresAuth: true, adminOnly: true }
  },
  {
    path: '/climbers',
    component: Climbers,
    meta: { requiresAuth: true, adminOnly: true }
  },
  {
    path: '/teams',
    component: Teams,
    meta: { requiresAuth: true, adminOnly: true }
  },
  {
    path: '/ascents',
    component: Ascents,
    meta: { requiresAuth: true, adminOnly: true }
  },
  {
    path: '/incidents',
    component: Incidents,
    meta: { requiresAuth: true, adminOnly: true }
  },
  {
    path: '/analytics',
    component: Analytics,
    meta: { requiresAuth: true, adminOnly: true }
  },
  {
    path: '/reports',
    component: Reports,
    meta: { requiresAuth: true, adminOnly: true }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

router.beforeEach(async to => {
  if (token.value && !user.value) {
    try {
      await loadUser()
    } catch (error) {
      if (to.meta.adminOnly) {
        return token.value ? '/' : '/login'
      }
    }
  }

  if (to.meta.requiresAuth && !token.value) {
    return '/login'
  }

  if (to.meta.guestOnly && token.value) {
    return '/'
  }

  if (to.meta.adminOnly && !user.value?.is_staff) {
    return '/'
  }
})

export default router