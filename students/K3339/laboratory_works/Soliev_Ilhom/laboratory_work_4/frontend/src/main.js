import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'
import './assets/main.css'

import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import { ru } from 'vuetify/locale'

import App from './App.vue'
import router from './router'

const vuetify = createVuetify({
  components,
  directives,
  locale: { locale: 'ru', messages: { ru } },
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        colors: { primary: '#2e7d32', secondary: '#f9a825' },
      },
    },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
