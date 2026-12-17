import { createRouter, createWebHistory } from 'vue-router'
import ProfileView from '../views/ProfileView.vue'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import HomeView from '../views/HomeView.vue'
import AnimalsView from '../views/AnimalsView.vue'
import AnimalDetailsView from '../views/AnimalDetailsView.vue'
import DietsView from '../views/DietsView.vue'
import PlacementView from '../views/PlacementView.vue'
import EmployeesView from '../views/EmployeesView.vue'
import LeasesView from '../views/LeasesView.vue'
import ReportsView from '../views/ReportsView.vue'
import SpeciesView from '../views/SpeciesView.vue'
const router = createRouter({
    history: createWebHistory(),

    routes: [
        {
            path: '/',
            redirect: '/login'
        },
        {
            path: '/login',
            component: LoginView
        },
        {
            path: '/register',
            component: RegisterView
        },
        {
            path: '/home',
            component: HomeView,
            meta: { requiresAuth: true }
        },
        {
            path: '/profile',
            component: ProfileView,
            meta: { requiresAuth: true }
        },
        {
            path: '/animals',
            component: AnimalsView,
            meta: { requiresAuth: true }
        },
        {
            path: '/animals/:id',
            component: AnimalDetailsView,
            meta: { requiresAuth: true }
        },
        {
            path: '/diets',
            component: DietsView,
            meta: { requiresAuth: true }
        },
        {
            path: '/placement',
            component: PlacementView,
            meta: { requiresAuth: true }
        },
        {
            path: '/employees',
            component: EmployeesView,
            meta: { requiresAuth: true }
        },
        {
            path: '/leases',
            component: LeasesView,
            meta: { requiresAuth: true }
        },
        {
            path: '/reports',
            component: ReportsView,
            meta: { requiresAuth: true }
        },
        {
            path: '/species',
            component: SpeciesView,
            meta: { requiresAuth: true }
        },
    ]
})

router.beforeEach((to) => {
    const token = localStorage.getItem('token')

    if (to.meta.requiresAuth && !token) {
        return '/login'
    }

    if (token && ['/login', '/register'].includes(to.path)) {
        return '/home'
    }
})

export default router