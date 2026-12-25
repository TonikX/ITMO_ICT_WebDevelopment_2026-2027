import { createRouter, createWebHistory } from 'vue-router'
import { token } from './api'
import Account from './views/Account.vue'
import Directory from './views/Directory.vue'
import Schedule from './views/Schedule.vue'
import Grades from './views/Grades.vue'
import Analytics from './views/Analytics.vue'
import Practice from './views/Practice.vue'

export const sections = {
  schedule: 'Расписание',
  classes: 'Классы',
  students: 'Ученики',
  teachers: 'Учителя',
  subjects: 'Предметы',
  rooms: 'Кабинеты',
  grades: 'Оценки',
  analytics: 'Аналитика',
}
const pages = { schedule: Schedule, grades: Grades, analytics: Analytics }
const router = createRouter({
  history: createWebHistory(),
  routes: [
    ...Object.keys(sections).map((name) => ({
      path: '/' + name,
      name,
      component: pages[name] || Directory,
    })),
    ...['login', 'register', 'profile'].map((name) => ({ path: '/' + name, name, component: Account })),
    { path: '/hi', component: Practice },
    { path: '/warriors', component: Practice },
    { path: '/:pathMatch(.*)*', redirect: '/schedule' },
  ],
})
router.beforeEach((to) => {
  if (!token.value && !['login', 'register'].includes(to.name))
    return { name: 'login', query: { next: to.path } }
  if (token.value && ['login', 'register'].includes(to.name)) return '/schedule'
})
export default router
