import { createApp } from 'vue'
import { createPinia } from 'pinia'
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

import App from './App.vue'
import router from './router'

const vuetify = createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: 'airportLight',
    themes: {
      airportLight: {
        dark: false,
        colors: {
          primary: '#0F4C81',
          secondary: '#1E88E5',
          accent: '#00ACC1',
          background: '#F4F7FB',
          surface: '#FFFFFF',
          success: '#2E7D32',
          warning: '#ED6C02',
          error: '#D32F2F'
        }
      }
    }
  }
})

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(vuetify)
app.mount('#app')
