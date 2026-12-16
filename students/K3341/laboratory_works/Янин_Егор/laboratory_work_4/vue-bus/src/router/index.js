import { createRouter, createWebHistory } from 'vue-router'
import DriverManagment from '@/views/DriverManagment.vue'
import AuthView from '@/views/AuthView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/management/drivers',
      name: 'DriverManagment',
      component: DriverManagment
    },
    {
      path: '/auth',
      name: 'AuthView',
      component: AuthView
    }
  ],
})

export default router
