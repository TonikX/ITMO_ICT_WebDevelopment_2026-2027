import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import { VAlert, VApp, VAppBar, VAppBarTitle, VBtn, VCard, VCardActions, VCardText, VCardTitle, VCol, VContainer, VForm, VIcon, VList, VListItem, VMain, VProgressLinear, VRow, VSelect, VTextField } from 'vuetify/components'
import * as directives from 'vuetify/directives'
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import App from './App.vue'
import HelloView from './views/HelloView.vue'
import WarriorsView from './views/WarriorsView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/hi' },
    { path: '/hi', component: HelloView },
    { path: '/warriors', component: WarriorsView },
    { path: '/:pathMatch(.*)*', redirect: '/hi' },
  ],
})

const vuetify = createVuetify({ components: { VAlert, VApp, VAppBar, VAppBarTitle, VBtn, VCard, VCardActions, VCardText, VCardTitle, VCol, VContainer, VForm, VIcon, VList, VListItem, VMain, VProgressLinear, VRow, VSelect, VTextField }, directives })
createApp(App).use(router).use(vuetify).mount('#app')
