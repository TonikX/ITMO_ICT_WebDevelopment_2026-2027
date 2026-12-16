import { createRouter, createWebHistory } from 'vue-router'
import DriverManagment from '@/views/DriverManagment.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/management/drivers',
      name: 'DriverManagment',
      component: DriverManagment
    }
  ],
})

export default router
