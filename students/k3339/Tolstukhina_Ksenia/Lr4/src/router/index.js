import { createRouter, createWebHistory } from 'vue-router'
import { auth } from '@/stores/auth'

const routes = [
  { path: '/', redirect: '/ascents' },
  { path: '/login',    component: () => import('@/views/LoginView.vue'),    meta: { public: true } },
  { path: '/register', component: () => import('@/views/RegisterView.vue'), meta: { public: true } },
  { path: '/profile',  component: () => import('@/views/ProfileView.vue') },

  { path: '/mountains', component: () => import('@/views/MountainsView.vue') },
  { path: '/climbers',  component: () => import('@/views/ClimbersView.vue'), meta: { adminOnly: true } },
  { path: '/incidents', component: () => import('@/views/IncidentsView.vue') },

  { path: '/ascents',        component: () => import('@/views/AscentsView.vue') },
  { path: '/ascents/new',    component: () => import('@/views/AscentsCreateView.vue'), meta: { adminOnly: true } },
  { path: '/ascents/:id',    component: () => import('@/views/AscentsDetailView.vue'), props: true },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(async (to) => {
  if (auth.isAuthed && !auth.user) { await auth.fetchMe().catch(() => {}) }
  if (!to.meta.public && !auth.isAuthed) return '/login'
  if (to.meta.public && auth.isAuthed) return '/ascents'
  if (to.meta.adminOnly && !auth.isAdmin) return '/ascents'
  return true
})

export default router