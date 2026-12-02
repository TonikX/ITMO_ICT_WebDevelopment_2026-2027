import { createRouter, createWebHistory } from 'vue-router'

import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import Dashboard from '../views/Dashboard.vue'
import Profile from '../views/Profile.vue'
import Flights from '../views/Flights.vue'
import Aircraft from '../views/Aircraft.vue'
import Employees from '../views/Employees.vue'
import Crews from '../views/Crews.vue'

const routes = [
  { path: '/', component: Login },
  { path: '/login', component: Login },
  { path: '/register', component: Register },
  { path: '/dashboard', component: Dashboard },
  { path: '/profile', component: Profile },
  { path: '/flights', component: Flights },
  { path: '/aircraft', component: Aircraft },
  { path: '/employees', component: Employees },
  { path: '/crews', component: Crews },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Проверка авторизации перед открытием страницы
router.beforeEach((to) => {
  const token = localStorage.getItem('token')

  // Без авторизации доступны только вход и регистрация
  if (
    !token &&
    to.path !== '/login' &&
    to.path !== '/register' &&
    to.path !== '/'
  ) {
    return '/login'
  }
})

export default router