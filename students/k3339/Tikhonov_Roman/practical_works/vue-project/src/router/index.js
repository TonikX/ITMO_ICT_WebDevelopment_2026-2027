import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import Hello from '@/components/Hello.vue'
import WarriorsView from '@/views/WarriorsView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/hi',
      component: Hello,
    },
    {
      path: '/warriors',
      component: WarriorsView,
    },
  ],
})

export default router
