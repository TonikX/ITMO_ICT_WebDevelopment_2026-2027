import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import {
  VAlert, VApp, VBtn, VCard, VCardText, VCardTitle,
  VMain, VTab, VTabs, VTextField,
} from 'vuetify/components'
import 'vuetify/styles'
import App from './App.vue'
import './style.css'

const vuetify = createVuetify({
  components: {
    VAlert, VApp, VBtn, VCard, VCardText, VCardTitle,
    VMain, VTab, VTabs, VTextField,
  },
  theme: {
    defaultTheme: 'school',
    themes: {
      school: {
        dark: false,
        colors: {
          background: '#f4f3ed',
          surface: '#fffefa',
          primary: '#244941',
          'on-surface': '#263733',
        },
      },
    },
  },
  defaults: {
    VTextField: { variant: 'outlined' },
    VBtn: { rounded: 'lg' },
  },
})

createApp(App).use(vuetify).mount('#app')
