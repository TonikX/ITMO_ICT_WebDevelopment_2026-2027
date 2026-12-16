import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'

import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

const app = createApp(App)

const vuetify = createVuetify({ components, directives })

app.use(createPinia()).use(vuetify)
app.use(router)

window.addEventListener('auth:expired', () => {
  router.replace({ name: 'AuthView' })
})

app.mount('#app')
