import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import {
  VAlert, VApp, VAutocomplete, VBtn, VCard, VCardActions, VCardText, VCardTitle, VDialog,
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
    VAlert, VApp, VAutocomplete, VBtn, VCard, VCardActions, VCardText, VCardTitle, VDialog,
    VMain, VProgressLinear, VSelect, VTable, VTextField,
  },
  defaults: {
    VTextField: { variant: 'outlined', density: 'comfortable' },
    VAutocomplete: { variant: 'outlined', density: 'comfortable' },
    VSelect: { variant: 'outlined', density: 'comfortable' },
    VBtn: { rounded: 'sm', elevation: 0 },
  },
  theme: {
    defaultTheme: 'school',
    themes: {
      school: {
        dark: false,
        colors: {
          background: '#faf9f4',
          surface: '#ffffff',
          primary: '#195846',
          error: '#a33926',
          success: '#14624e',
          'on-background': '#242e2b',
          'on-surface': '#242e2b',
        },
      },
    },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
