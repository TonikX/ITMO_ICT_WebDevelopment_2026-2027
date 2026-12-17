import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/vacancies' },
  { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue') },
  { path: '/register', name: 'register', component: () => import('@/views/RegisterView.vue') },
  { path: '/profile', name: 'profile', component: () => import('@/views/ProfileView.vue') },
  { path: '/professions', name: 'professions', component: () => import('@/views/ProfessionsView.vue') },
  { path: '/educations', name: 'educations', component: () => import('@/views/EducationsView.vue') },
  { path: '/employers', name: 'employers', component: () => import('@/views/EmployersView.vue') },
  { path: '/employers/:id', name: 'employer-detail', component: () => import('@/views/EmployerDetailView.vue') },
  { path: '/vacancies', name: 'vacancies', component: () => import('@/views/VacanciesView.vue') },
  { path: '/applicants', name: 'applicants', component: () => import('@/views/ApplicantsView.vue') },
  { path: '/applicants/:id', name: 'applicant-detail', component: () => import('@/views/ApplicantDetailView.vue') },
  { path: '/applications', name: 'applications', component: () => import('@/views/ApplicationsView.vue') },
  { path: '/courses', name: 'courses', component: () => import('@/views/CoursesView.vue') },
  { path: '/allowances', name: 'allowances', component: () => import('@/views/AllowancesView.vue') },
  { path: '/reports', name: 'reports', component: () => import('@/views/ReportsView.vue') }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

router.beforeEach((to) => {
  const publicPages = ['login', 'register']
  if (!publicPages.includes(to.name) && !localStorage.getItem('token')) {
    return '/login'
  }
})

export default router
