import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import {
  VAlert, VApp, VBtn, VCard, VCardActions, VCardText, VCardTitle, VDialog,
  VMain, VProgressLinear, VSelect, VTable, VTextField,
} from 'vuetify/components'
import { aliases, mdi } from 'vuetify/iconsets/mdi-svg'
import { ru } from 'vuetify/locale'
import 'vuetify/styles'
import App from './App.vue'
import router from './router'
import './styles.css'

const vuetify = createVuetify({
  icons: { defaultSet: 'mdi', aliases, sets: { mdi } },
  locale: { locale: 'ru', messages: { ru } },
  components: {
    VAlert, VApp, VBtn, VCard, VCardActions, VCardText, VCardTitle, VDialog,
    VMain, VProgressLinear, VSelect, VTable, VTextField,
  },
  defaults: {
    VTextField: { variant: 'outlined', density: 'comfortable' },
    VSelect: { variant: 'outlined', density: 'comfortable' },
    VBtn: { rounded: 'lg' },
  },
  theme: {
    defaultTheme: 'school',
    themes: {
      school: {
        dark: false,
        colors: {
          background: '#f4f6fb',
          surface: '#ffffff',
          primary: '#324b96',
          error: '#aa263f',
          success: '#14624e',
          'on-background': '#17223c',
          'on-surface': '#17223c',
        },
      },
    },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
