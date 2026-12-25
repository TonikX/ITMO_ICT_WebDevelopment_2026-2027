/**
 * Маршрутизация SPA (Vue Router 4) с ленивой загрузкой страниц
 * и глобальной проверкой авторизации и роли библиотекаря.
 */
import { createRouter, createWebHistory } from 'vue-router'
import AppLayout from '../layouts/AppLayout.vue'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/LoginView.vue'),
    meta: { guestOnly: true, title: 'Вход' },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('../views/RegisterView.vue'),
    meta: { guestOnly: true, title: 'Регистрация' },
  },
  {
    path: '/',
    component: AppLayout,
    meta: { requiresAuth: true },
    redirect: '/books',
    children: [
      {
        path: 'profile',
        name: 'profile',
        component: () => import('../views/ProfileView.vue'),
        meta: { title: 'Личный кабинет' },
      },
      {
        path: 'books',
        name: 'books',
        component: () => import('../views/BooksView.vue'),
        meta: { title: 'Книги и экземпляры' },
      },
      {
        path: 'books/:id',
        name: 'book-detail',
        component: () => import('../views/BookDetailView.vue'),
        meta: { title: 'Карточка издания' },
      },
      {
        path: 'halls',
        name: 'halls',
        component: () => import('../views/HallsView.vue'),
        meta: { title: 'Читальные залы' },
      },
      {
        path: 'halls/:id',
        name: 'hall-detail',
        component: () => import('../views/HallDetailView.vue'),
        meta: { title: 'Читальный зал' },
      },
      {
        path: 'readers',
        name: 'readers',
        component: () => import('../views/ReadersView.vue'),
        meta: { title: 'Читатели', librarianOnly: true },
      },
      {
        path: 'loans',
        name: 'loans',
        component: () => import('../views/LoansView.vue'),
        meta: { title: 'Выдача и возврат' },
      },
      {
        path: 'reports',
        name: 'reports',
        component: () => import('../views/ReportsView.vue'),
        meta: { title: 'Отчёты и аналитика', librarianOnly: true },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/books',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// Глобальный guard: инициализирует сессию, ограничивает гостевые и служебные разделы
router.beforeEach(async (to) => {
  const auth = useAuthStore()

  if (!auth.initialized) {
    await auth.init()
  }

  const requiresAuth = to.matched.some((record) => record.meta.requiresAuth)
  const guestOnly = to.matched.some((record) => record.meta.guestOnly)
  const librarianOnly = to.matched.some((record) => record.meta.librarianOnly)

  if (requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (guestOnly && auth.isAuthenticated) {
    return { name: 'books' }
  }

  if (librarianOnly && !auth.isLibrarian) {
    return { name: 'books' }
  }

  return true
})

router.afterEach((to) => {
  const pageTitle = to.meta?.title
  document.title = pageTitle ? `${pageTitle} — ИС Библиотека` : 'ИС Библиотека'
})

export default router
