import { createRouter, createWebHistory } from 'vue-router'
import AppShell from '@/components/AppShell.vue'
import DriverManagment from '@/views/DriverManagment.vue'
import DriverDetails from '@/views/DriverDetails.vue'
import HomeView from '@/views/HomeView.vue'
import AuthView from '@/views/AuthView.vue'
import SectionPlaceholder from '@/views/SectionPlaceholder.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: AppShell,
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'Home',
          component: HomeView,
        },
        {
          path: 'management/drivers',
          name: 'DriverManagment',
          component: DriverManagment,
        },
        {
          path: 'management/drivers/:id',
          name: 'DriverDetails',
          component: DriverDetails,
          props: true,
        },
        {
          path: 'management/buses',
          name: 'Buses',
          component: SectionPlaceholder,
          props: {
            title: 'Автобусы',
            description: 'Раздел управления автобусами пока не реализован.',
          },
        },
        {
          path: 'management/routes',
          name: 'Routes',
          component: SectionPlaceholder,
          props: {
            title: 'Маршруты',
            description: 'Раздел управления маршрутами пока не реализован.',
          },
        },
        {
          path: 'management/schedules',
          name: 'Schedules',
          component: SectionPlaceholder,
          props: {
            title: 'Расписания',
            description: 'Раздел управления расписаниями пока не реализован.',
          },
        },
      ],
    },
    {
      path: '/auth',
      name: 'AuthView',
      component: AuthView,
    },
  ],
})

router.beforeEach((to) => {
  const isAuthenticated = Boolean(localStorage.getItem('access'))

  if (to.matched.some((record) => record.meta.requiresAuth) && !isAuthenticated) {
    return { name: 'AuthView' }
  }

  if (to.name === 'AuthView' && isAuthenticated) {
    return { name: 'Home' }
  }
})

export default router
