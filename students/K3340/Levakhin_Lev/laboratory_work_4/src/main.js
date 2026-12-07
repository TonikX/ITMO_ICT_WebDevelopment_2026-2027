import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { aliases, mdi } from 'vuetify/iconsets/mdi-svg'
import {
  VAlert, VApp, VBtn, VCard, VCheckbox, VDialog, VProgressLinear, VSelect,
  VTable, VTextarea, VTextField,
} from 'vuetify/components'
import 'vuetify/styles'
import './styles.css'
import App from './App.vue'
import router from './router.js'

const vuetify = createVuetify({
  icons: { defaultSet: 'mdi', aliases, sets: { mdi } },
  components: {
    VAlert, VApp, VBtn, VCard, VCheckbox, VDialog, VProgressLinear, VSelect,
    VTable, VTextarea, VTextField,
  },
  defaults: {
    VBtn: { flat: true },
    VTextField: { variant: 'outlined', density: 'comfortable' },
    VTextarea: { variant: 'outlined', density: 'comfortable', rows: 3 },
    VSelect: { variant: 'outlined', density: 'comfortable' },
  },
  theme: {
    defaultTheme: 'zoo',
    themes: {
      zoo: {
        dark: false,
        colors: {
          background: '#f4f3ed', surface: '#ffffff', primary: '#315b47',
          error: '#9e382e', success: '#336448',
        },
      },
    },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
