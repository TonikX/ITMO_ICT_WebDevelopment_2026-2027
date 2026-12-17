import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { setUnauthorizedHandler } from '@/api/http'

const routes = [
  // --- Авторизация ---
  { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { guest: true, title: 'Вход' } },
  { path: '/register', name: 'register', component: () => import('@/views/RegisterView.vue'), meta: { guest: true, title: 'Регистрация' } },
  { path: '/profile', name: 'profile', component: () => import('@/views/ProfileView.vue'), meta: { title: 'Профиль' } },

  // --- Работа библиотекаря ---
  { path: '/', name: 'home', component: () => import('@/views/HomeView.vue'), meta: { title: 'Главная' } },
  { path: '/readers', name: 'readers', component: () => import('@/views/ReadersView.vue'), meta: { title: 'Читатели' } },
  { path: '/readers/:id', name: 'reader', component: () => import('@/views/ReaderDetailView.vue'), props: true, meta: { title: 'Читатель' } },
  { path: '/readers/expired', name: 'expired', component: () => import('@/views/ExpiredReadersView.vue'), meta: { title: 'Перерегистрация' } },
  { path: '/books', name: 'books', component: () => import('@/views/BooksView.vue'), meta: { title: 'Книги' } },
  { path: '/books/:id', name: 'book', component: () => import('@/views/BookDetailView.vue'), props: true, meta: { title: 'Книга' } },
  { path: '/copies', name: 'copies', component: () => import('@/views/CopiesView.vue'), meta: { title: 'Экземпляры' } },
  { path: '/loans', name: 'loans', component: () => import('@/views/LoansView.vue'), meta: { title: 'Выдачи' } },
  { path: '/rooms', name: 'rooms', component: () => import('@/views/RoomsView.vue'), meta: { title: 'Читальные залы' } },
  {
    path: '/sections', name: 'sections', component: () => import('@/views/DictionaryView.vue'),
    props: { resource: 'sections', field: 'name', fieldLabel: 'Название', title: 'Разделы' },
    meta: { title: 'Разделы' },
  },
  {
    path: '/publishers', name: 'publishers', component: () => import('@/views/DictionaryView.vue'),
    props: { resource: 'publishers', field: 'name', fieldLabel: 'Название', title: 'Издательства' },
    meta: { title: 'Издательства' },
  },
  {
    path: '/authors', name: 'authors', component: () => import('@/views/DictionaryView.vue'),
    props: { resource: 'authors', field: 'full_name', fieldLabel: 'ФИО', title: 'Авторы', withBooks: true },
    meta: { title: 'Авторы' },
  },
  { path: '/analytics', name: 'analytics', component: () => import('@/views/AnalyticsView.vue'), meta: { title: 'Аналитика' } },
  { path: '/report', name: 'report', component: () => import('@/views/ReportView.vue'), meta: { title: 'Отчёт за месяц' } },

  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// Все страницы, кроме входа и регистрации, доступны только авторизованному пользователю
router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.guest) {
    return auth.isAuthenticated ? { name: 'home' } : true
  }
  if (!auth.isAuthenticated) {
    return { name: 'login', query: { next: to.fullPath } }
  }
  if (!auth.user) {
    try {
      await auth.fetchMe()
    } catch {
      auth.clear()
      return { name: 'login' }
    }
  }
  return true
})

router.afterEach((to) => {
  document.title = `${to.meta.title || 'Библиотека'} — Библиотека`
})

// Сервер ответил 401 (токен удалён или устарел) — выходим
setUnauthorizedHandler(() => {
  const auth = useAuthStore()
  auth.clear()
  if (router.currentRoute.value.name !== 'login') router.push({ name: 'login' })
})

export default router
