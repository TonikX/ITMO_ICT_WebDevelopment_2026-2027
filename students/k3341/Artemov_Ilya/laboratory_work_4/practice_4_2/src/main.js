import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import Hello from './components/Hello.vue'
import WarriorsView from './views/WarriorsView.vue'
import TutorialView from './views/TutorialView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/hi' },
    { path: '/hi', component: Hello },
    { path: '/warriors', component: WarriorsView },
    { path: '/tutorial', component: TutorialView },
  ],
})
createApp(App).use(router).mount('#app')
