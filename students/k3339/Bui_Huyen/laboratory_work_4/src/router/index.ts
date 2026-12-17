import { createRouter, createWebHistory } from 'vue-router'
import pinia from '@/stores/pinia'
import { useAuthStore } from '@/stores/auth'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    guestOnly?: boolean
    adminOnly?: boolean
    title?: string
    sectionKey?: string
    resourceKey?: string
  }
}

const resourceRoutes = [
  'species','habitat-zones','diet-types','diets','animal-diets',
  'departments','buildings','enclosures','features','enclosure-features','animal-placements',
  'employees','keepers','veterinarians','animal-keepers','animal-veterinarians',
  'bird-wintering','animal-hibernation','organizations','animal-purchases','animal-rentals',
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', component: () => import('@/layouts/DefaultLayout.vue'), meta: { requiresAuth: true }, children: [
      { path: '', name: 'home', component: () => import('@/views/HomeView.vue'), meta: { title: 'Панель управления' } },
      { path: 'account', name: 'account', component: () => import('@/views/AccountView.vue'), meta: { title: 'Учётная запись' } },
      { path: 'admin/users', name: 'admin-users', component: () => import('@/views/AdminUsersView.vue'), meta: { title: 'Управление пользователями', adminOnly: true } },
      { path: 'admin/settings', name: 'admin-settings', component: () => import('@/views/SystemSettingsView.vue'), meta: { title: 'Настройки системы', adminOnly: true } },
      { path: 'animals', name: 'animals', component: () => import('@/views/AnimalsView.vue'), meta: { title: 'Животные' } },
      { path: 'directories', name: 'directories', component: () => import('@/views/SectionView.vue'), meta: { title: 'Справочники', sectionKey: 'directories' } },
      { path: 'zoo-structure', name: 'zoo-structure', component: () => import('@/views/SectionView.vue'), meta: { title: 'Структура зоопарка и размещение', sectionKey: 'structure' } },
      { path: 'staff', name: 'staff', component: () => import('@/views/SectionView.vue'), meta: { title: 'Сотрудники', sectionKey: 'staff' } },
      { path: 'acquisitions-rentals', name: 'acquisitions-rentals', component: () => import('@/views/SectionView.vue'), meta: { title: 'Приобретение и аренда', sectionKey: 'operations' } },
      { path: 'analytics', name: 'analytics', component: () => import('@/views/AnalyticsView.vue'), meta: { title: 'Аналитика и отчёты' } },
      ...resourceRoutes.map((key) => ({ path: `management/${key}`, name: `resource-${key}`, component: () => import('@/views/ResourceView.vue'), meta: { title: 'Управление данными', resourceKey: key } })),
    ] },
    { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { guestOnly: true } },
    { path: '/register', name: 'register', component: () => import('@/views/RegisterView.vue'), meta: { guestOnly: true } },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore(pinia)
  await auth.initialize()
  if (to.matched.some((record) => record.meta.requiresAuth) && !auth.isAuthenticated) return { name: 'login', query: { redirect: to.fullPath } }
  if (to.meta.guestOnly && auth.isAuthenticated) return { name: 'home' }
  if (to.meta.adminOnly && auth.user?.role !== 'Admin') return { name: 'home' }
  return true
})
export default router
