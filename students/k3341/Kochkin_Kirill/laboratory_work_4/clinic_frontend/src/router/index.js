import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import DoctorsView from '../views/DoctorsView.vue'
import PatientsView from '../views/PatientsView.vue'
import AppointmentsView from '../views/AppointmentsView.vue'
import ReportsView from '../views/ReportsView.vue'
import ProfileView from '../views/ProfileView.vue'
import { currentUser, restoreSession } from '../session'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        { path: '/', redirect: '/appointments' },
        { path: '/login', component: LoginView, meta: { guest: true } },
        { path: '/register', component: RegisterView, meta: { guest: true } },
        { path: '/doctors', component: DoctorsView },
        { path: '/patients', component: PatientsView, meta: { staff: true } },
        { path: '/appointments', component: AppointmentsView },
        { path: '/reports', component: ReportsView, meta: { staff: true } },
        { path: '/profile', component: ProfileView },
    ],
})

router.beforeEach(async (to) => {
    try {
        await restoreSession()
    } catch (error) {
        if (!to.meta.guest) return { path: '/login', query: { redirect: to.fullPath } }
    }

    if (to.meta.guest) {
        return currentUser.value ? '/appointments' : true
    }
    if (!currentUser.value) return { path: '/login', query: { redirect: to.fullPath } }
    if (to.meta.staff && !currentUser.value.is_staff) return '/appointments'
})

export default router
