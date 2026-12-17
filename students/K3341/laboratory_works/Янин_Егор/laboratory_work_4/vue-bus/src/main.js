import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'

import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import {
  VAlert,
  VApp,
  VAppBar,
  VAppBarNavIcon,
  VBtn,
  VCard,
  VCardText,
  VCardTitle,
  VCol,
  VContainer,
  VForm,
  VList,
  VListItem,
  VMain,
  VNavigationDrawer,
  VProgressLinear,
  VRow,
  VSelect,
  VSpacer,
  VTextField,
  VToolbarTitle,
  VDivider,
  VTabs,
  VTab,
  VTable,
} from 'vuetify/components'
import * as directives from 'vuetify/directives'

const app = createApp(App)

const vuetify = createVuetify({
  components: {
    VAlert,
    VApp,
    VAppBar,
    VAppBarNavIcon,
    VBtn,
    VCard,
    VCardText,
    VCardTitle,
    VCol,
    VContainer,
    VForm,
    VList,
    VListItem,
    VMain,
    VNavigationDrawer,
    VProgressLinear,
    VRow,
    VSelect,
    VSpacer,
    VTextField,
    VToolbarTitle,
    VDivider,
    VTabs,
    VTab,
    VTable,
  },
  directives,
})

app.use(createPinia()).use(vuetify)
app.use(router)

window.addEventListener('auth:expired', () => {
  router.replace({ name: 'AuthView' })
})

app.mount('#app')
