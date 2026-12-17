import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import 'vuetify/styles'
import './assets/main.css'
import { createVuetify } from 'vuetify'
import { VApp, VMain } from 'vuetify/components'

const vuetify = createVuetify({ components: { VApp, VMain } })
createApp(App).use(router).use(vuetify).mount('#app')
