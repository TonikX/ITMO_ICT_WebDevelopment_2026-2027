import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { VApp, VMain, VContainer, VBtn } from 'vuetify/components'
import 'vuetify/styles'
import App from './App.vue'
import router from './router/index.js'

createApp(App).use(router).use(createVuetify({ components: { VApp, VMain, VContainer, VBtn } })).mount('#app')
