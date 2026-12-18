import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import 'vuetify/styles'

import App from './App.vue'
import router from './router'
import { fetchMe } from './auth'

const vuetify = createVuetify({ components, directives })

fetchMe().finally(() => {
  createApp(App).use(router).use(vuetify).mount('#app')
})
