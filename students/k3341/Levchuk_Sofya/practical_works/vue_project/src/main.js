import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import Hello from './components/Hello.vue'
import Warriors from './views/Warriors.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/hi' },
    { path: '/hi', component: Hello },
    { path: '/warriors', component: Warriors },
  ],
})

createApp(App).use(router).mount('#app')
