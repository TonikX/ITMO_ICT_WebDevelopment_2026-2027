import { createRouter, createWebHashHistory } from 'vue-router'
import Auth from './views/Auth.vue'
import Dashboard from './views/Dashboard.vue'
import Records from './views/Records.vue'
import Loans from './views/Loans.vue'
import Analytics from './views/Analytics.vue'
import Report from './views/Report.vue'
import Profile from './views/Profile.vue'
import { session, setExpireHandler } from './session.js'

export const navigation = [
  { path: '/', title: 'Обзор', component: Dashboard },
  ...[['halls', 'Читальные залы'], ['readers', 'Читатели'], ['books', 'Каталог книг'], ['copies', 'Экземпляры']]
    .map(([resource, title]) => ({ path: '/' + resource, title, component: Records, props: { resource } })),
  { path: '/issue', title: 'Выдача экземпляра', component: Loans, props: { issue: true } },
  { path: '/loans', title: 'Выдачи и возврат', component: Loans },
  { path: '/analytics', title: 'Аналитика', component: Analytics },
  { path: '/report', title: 'Ежемесячный отчёт', component: Report },
  { path: '/profile', title: 'Личный кабинет', component: Profile },
]

export const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    ...navigation,
    { path: '/login', component: Auth, meta: { public: true } },
    { path: '/register', component: Auth, props: { registration: true }, meta: { public: true } },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})
router.beforeEach(to => {
  if (!to.meta.public && !session.authenticated) return { path: '/login', query: { next: to.path } }
  if (to.meta.public && session.authenticated) return '/'
  return true
})
setExpireHandler(() => router.replace('/login'))
