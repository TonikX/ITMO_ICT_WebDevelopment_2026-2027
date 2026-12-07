import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import { VApp, VBtn, VSelect, VTextField } from 'vuetify/components'
import { aliases, mdi } from 'vuetify/iconsets/mdi-svg'
import 'vuetify/styles'
import Practice from './Practice.vue'
import Hello from './components/Hello.vue'
import Warriors from './views/Warriors.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/hi' },
    { path: '/hi', component: Hello },
    { path: '/warriors', component: Warriors },
  ],
})
const vuetify = createVuetify({
  components: { VApp, VBtn, VSelect, VTextField },
  icons: { defaultSet: 'mdi', aliases, sets: { mdi } },
})
createApp(Practice).use(router).use(vuetify).mount('#practice')
