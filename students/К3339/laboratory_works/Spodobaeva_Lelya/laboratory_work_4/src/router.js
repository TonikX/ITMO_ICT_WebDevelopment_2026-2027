import { createRouter, createWebHistory } from 'vue-router'
import { session } from './api.js'
import HomeView from './views/HomeView.vue'
import AccountView from './views/AccountView.vue'
import LoginView from './views/LoginView.vue'
import RegisterView from './views/RegisterView.vue'

export const sections = [
  { path: '/', name: 'home', title: 'Главная', icon: 'mdi-view-dashboard-outline' },
  { path: '/books', name: 'books', title: 'Книги и авторы', icon: 'mdi-book-open-variant-outline' },
  { path: '/copies', name: 'copies', title: 'Экземпляры', icon: 'mdi-bookshelf' },
  { path: '/readers', name: 'readers', title: 'Читатели', icon: 'mdi-account-group-outline' },
  { path: '/rooms', name: 'rooms', title: 'Читальные залы', icon: 'mdi-door-open' },
  { path: '/loans', name: 'loans', title: 'Выдача и возврат', icon: 'mdi-swap-horizontal' },
  { path: '/analytics', name: 'analytics', title: 'Аналитика', icon: 'mdi-chart-box-outline' },
  { path: '/reports', name: 'reports', title: 'Отчёты', icon: 'mdi-file-document-outline' },
]

const sectionViews = {
  home: HomeView,
  books: () => import('./views/BooksView.vue'),
  copies: () => import('./views/CopiesView.vue'),
  readers: () => import('./views/ReadersView.vue'),
  rooms: () => import('./views/RoomsView.vue'),
  loans: () => import('./views/LoansView.vue'),
  analytics: () => import('./views/AnalyticsView.vue'),
  reports: () => import('./views/ReportsView.vue'),
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/login', name: 'login', component: LoginView, meta: { title: 'Вход', guest: true } },
    { path: '/register', name: 'register', component: RegisterView, meta: { title: 'Регистрация', guest: true } },
    { path: '/account', name: 'account', component: AccountView, meta: { title: 'Личный кабинет', requiresAuth: true } },
    ...sections.map(({ path, name, title }) => ({
      path, name, component: sectionViews[name],
      meta: { title, requiresAuth: true },
    })),
    { path: '/:pathMatch(.*)*', redirect: { name: 'home' } },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !session.token) return { name: 'login' }
  if (to.meta.guest && session.token) return { name: 'home' }
  return true
})

export default router
