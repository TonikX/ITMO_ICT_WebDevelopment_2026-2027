import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { VApp, VBtn, VDialog, VSnackbar, VProgressLinear } from 'vuetify/components'
import { Ripple } from 'vuetify/directives'
import 'vuetify/styles'
import './style.css'
import router from './router'
import App from './App.vue'
import { restore } from './api'

const vuetify = createVuetify({
  components: { VApp, VBtn, VDialog, VSnackbar, VProgressLinear },
  directives: { Ripple },
  defaults: { VBtn: { variant: 'flat', rounded: 'sm' } }
})
restore().finally(() => createApp(App).use(router).use(vuetify).mount('#app'))
