import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { VApp, VMain, VBtn, VAlert, VCard, VProgressLinear, VSnackbar } from 'vuetify/components'
import 'vuetify/styles'
import App from './App.vue'
import { router } from './router.js'
import './styles.css'

const vuetify = createVuetify({
  components: { VApp, VMain, VBtn, VAlert, VCard, VProgressLinear, VSnackbar },
  theme: { defaultTheme: 'library', themes: { library: { dark: false, colors: {
    primary: '#245a50', background: '#f5f7f4', surface: '#ffffff', error: '#ac3736',
  } } } },
})
createApp(App).use(router).use(vuetify).mount('#app')
