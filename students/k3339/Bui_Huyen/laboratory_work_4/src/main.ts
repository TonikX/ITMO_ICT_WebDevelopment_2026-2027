import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'

import App from './App.vue'
import router from './router'
import pinia from './stores/pinia'

const vuetify = createVuetify()

createApp(App)
  .use(pinia)
  .use(router)
  .use(vuetify)
  .mount('#app')
