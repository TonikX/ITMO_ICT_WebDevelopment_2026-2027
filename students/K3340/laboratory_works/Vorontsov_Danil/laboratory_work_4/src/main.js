import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import { VApp, VBtn, VCard, VTable } from 'vuetify/components'
import 'vuetify/styles'
import App from './App.vue'
import Catalog from './Catalog.vue'
import Reports from './Reports.vue'
import Account from './Account.vue'
import Warriors from './Warriors.vue'
import './style.css'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/ascents' },
    { path: '/:kind(ascents|mountains|clubs|climbers)', component: Catalog, props: true },
    { path: '/stats', component: Reports },
    { path: '/report', component: Reports, props: { period: true } },
    { path: '/profile', component: Account },
    { path: '/practice', component: Warriors },
  ]
})
const ui = createVuetify({ components: { VApp, VBtn, VCard, VTable } })
createApp(App).use(router).use(ui).mount('#app')
