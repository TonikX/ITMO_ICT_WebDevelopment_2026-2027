import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import './style.css'
import './icons.css'

const vuetify = createVuetify({
  components, directives,
  theme: {
    defaultTheme: 'shelf',
    themes: {
      shelf: {
        dark: true,
        colors: {
          background: '#10151f', surface: '#192231', primary: '#a5dc78',
          secondary: '#99bcea', error: '#ff9999', success: '#a5dc78',
        },
      },
    },
  },
  defaults: {
    VTextField: { variant: 'outlined', density: 'comfortable' },
    VSelect: { variant: 'outlined', density: 'comfortable' },
    VTextarea: { variant: 'outlined' },
    VBtn: { rounded: 'lg' },
    VCard: { rounded: 'lg', elevation: 0 },
  },
})
createApp(App).use(router).use(vuetify).mount('#app')
