import { createRouter, createWebHistory } from 'vue-router'
import Hello from '@/components/Hello.vue'
import Warriors from '@/views/Warriors.vue'

const router = createRouter({
    history: createWebHistory(),
    routes: [
        { path: '/hi', component: Hello },
        { path: '/warriors', component: Warriors }
    ]
})

export default router