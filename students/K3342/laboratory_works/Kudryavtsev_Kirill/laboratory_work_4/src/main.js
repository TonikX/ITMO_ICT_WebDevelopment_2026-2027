import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import { VApp, VBtn, VDialog, VMain } from 'vuetify/components'
import 'vuetify/styles'
import './style.css'
import App from './App.vue'
import Account from './Account.vue'
import Directory from './Directory.vue'
import Trades from './Trades.vue'
import Lot from './Lot.vue'
import Analytics from './Analytics.vue'
import Report from './Report.vue'
import { token } from './api'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/trades' },
    { path: '/login', component: Account },
    { path: '/register', component: Account },
    { path: '/profile', component: Account },
    { path: '/trades', component: Trades },
    { path: '/lots/:id', component: Lot },
    { path: '/brokers', component: Directory },
    { path: '/products', component: Directory },
    { path: '/analytics', component: Analytics },
    { path: '/report', component: Report },
    { path: '/:pathMatch(.*)*', redirect: '/trades' },
  ],
})

router.beforeEach(to => {
  const guest = ['/login', '/register'].includes(to.path)
  if (!token.value && !guest) return '/login'
  if (token.value && guest) return '/trades'
})

const vuetify = createVuetify({
  components: { VApp, VBtn, VDialog, VMain },
  defaults: {
    VBtn: { variant: 'flat', color: '#216347', height: 40 },
    VDialog: { maxWidth: 500, scrollable: true },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
