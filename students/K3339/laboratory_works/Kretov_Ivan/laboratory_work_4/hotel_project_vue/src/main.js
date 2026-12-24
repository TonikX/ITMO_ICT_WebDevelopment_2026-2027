import '@mdi/font/css/materialdesignicons.css'
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

const vuetify = createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        colors: {
          primary: '#4149B7',
          'on-primary': '#FFFFFF',
          background: '#F2F4FC',
          'on-background': '#192344',
          surface: '#FFFFFF',
          'on-surface': '#192344',
          error: '#B32646',
          warning: '#945007',
          success: '#14694B'
        }
      }
    }
  },
  defaults: {
    VCard: { rounded: 'lg', variant: 'flat', border: true },
    VBtn: { rounded: 'lg', variant: 'flat' },
    VTextField: { variant: 'outlined', density: 'comfortable' },
    VSelect: { variant: 'outlined', density: 'comfortable' }
  }
})

createApp(App).use(router).use(vuetify).mount('#app')
