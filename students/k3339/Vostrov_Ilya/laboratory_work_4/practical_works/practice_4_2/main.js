import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import { VBtn, VApp, VMain } from 'vuetify/components'
import 'vuetify/styles'
import '../../src/style.css'
import App from './App.vue'
import Hello from './Hello.vue'
import Warriors from './Warriors.vue'
const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/hi', component: Hello },
    { path: '/', component: Warriors },
  ],
})
createApp(App)
  .use(router)
  .use(createVuetify({ components: { VApp, VMain, VBtn } }))
  .mount('#app')
