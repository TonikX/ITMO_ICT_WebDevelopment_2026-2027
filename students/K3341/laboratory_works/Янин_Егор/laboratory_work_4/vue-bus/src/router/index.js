import { createRouter, createWebHistory } from 'vue-router'
import AppShell from '@/components/AppShell.vue'
import DriverManagment from '@/views/DriverManagment.vue'
import DriverDetails from '@/views/DriverDetails.vue'
import BusManagment from '@/views/BusManagment.vue'
import BusDetails from '@/views/BusDetails.vue'
import RouteManagement from '@/views/RouteManagement.vue'
import RouteDetails from '@/views/RouteDetails.vue'
import ReportsView from '@/views/ReportsView.vue'
import HomeView from '@/views/HomeView.vue'
import AuthView from '@/views/AuthView.vue'
import DeparturesView from '@/views/DeparturesView.vue'
import ProfileView from '@/views/ProfileView.vue'
import Schedules from '@/views/Schedules.vue'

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
          component: BusManagment,
        },
        {
          path: 'management/buses/:id',
          name: 'BusDetails',
          component: BusDetails,
          props: true,
        },
        {
          path: 'management/routes',
          name: 'Routes',
          component: RouteManagement,
        },
        {
          path: 'management/routes/:id',
          name: 'RouteDetails',
          component: RouteDetails,
          props: true,
        },
        {
          path: 'management/schedules',
          name: 'Schedules',
          component: Schedules,
        },
        {
          path: 'management/departures',
          name: 'Departures',
          component: DeparturesView,
        },
        {
          path: 'reports',
          name: 'Reports',
          component: ReportsView,
        },
        {
          path: 'profile',
          name: 'Profile',
          component: ProfileView,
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
