import { createRouter, createWebHistory } from 'vue-router'
import DriverManagment from '@/views/DriverManagment.vue'
import AuthView from '@/views/AuthView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/management/drivers',
      name: 'DriverManagment',
      component: DriverManagment,
      meta: { requiresAuth: true },
    },
    {
      path: '/auth',
      name: 'AuthView',
      component: AuthView
    }
  ],
})

router.beforeEach((to) => {
  const isAuthenticated = Boolean(localStorage.getItem('access'))

  if (to.meta.requiresAuth && !isAuthenticated) {
    return { name: 'AuthView' }
  }

  if (to.name === 'AuthView' && isAuthenticated) {
    return { name: 'DriverManagment' }
  }
})

export default router
