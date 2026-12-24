import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { aliases, mdi } from 'vuetify/iconsets/mdi-svg'
import { ru } from 'vuetify/locale'
import 'vuetify/styles'
import '@fontsource-variable/manrope/index.css'
import './style.css'
import App from './App.vue'
import router from './router.js'

const field = { variant: 'outlined', density: 'comfortable', hideDetails: 'auto', color: 'primary' }
const vuetify = createVuetify({
  icons: { defaultSet: 'mdi', aliases, sets: { mdi } },
  locale: { locale: 'ru', messages: { ru } },
  defaults: {
    VTextField: field, VSelect: field, VTextarea: field, VAutocomplete: field,
    VBtn: { flat: true, height: 42, rounded: 'sm' },
    VAlert: { variant: 'tonal', rounded: 'sm', density: 'comfortable' }
  },
  theme: {
    defaultTheme: 'club',
    themes: {
      club: {
        dark: false,
        colors: {
          primary: '#1158a8', 'on-primary': '#ffffff', secondary: '#143c69',
          background: '#f6f9fc', surface: '#ffffff', 'on-surface': '#142f50',
          'on-background': '#142f50', error: '#ac3632', success: '#155a98'
        }
      }
    }
  }
})

createApp(App).use(vuetify).use(router).mount('#app')
