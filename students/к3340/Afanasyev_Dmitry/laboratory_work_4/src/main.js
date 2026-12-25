import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { VApp, VMain, VBtn, VDialog, VAlert, VProgressLinear } from 'vuetify/components'
import { Ripple } from 'vuetify/directives'
import 'vuetify/styles'
import './style.css'
import App from './App.vue'
import router from './router'

const vuetify = createVuetify({
  components: { VApp, VMain, VBtn, VDialog, VAlert, VProgressLinear },
  directives: { Ripple },
  defaults: { VBtn: { variant: 'flat', color: '#165ac2', rounded: 'lg', height: 40 } },
})
const app = createApp(App).use(router).use(vuetify)
router.isReady().then(() => app.mount('#app'))
