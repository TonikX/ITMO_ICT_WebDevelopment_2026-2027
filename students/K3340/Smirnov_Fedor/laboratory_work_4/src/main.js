import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import {
  VAlert, VApp, VAppBar, VBtn, VCard, VCardText, VChip, VCol, VContainer,
  VDivider, VList, VListItem, VMain, VMenu, VProgressLinear, VRow,
  VSelect, VSpacer, VTab, VTable, VTabs, VTextField
} from 'vuetify/components'
import { Ripple } from 'vuetify/directives'
import { ru } from 'vuetify/locale'
import 'vuetify/styles'
import './assets/main.css'
import App from './App.vue'
import router from './router'

const field = { variant: 'outlined', density: 'comfortable', hideDetails: 'auto' }

const vuetify = createVuetify({
  components: {
    VAlert, VApp, VAppBar, VBtn, VCard, VCardText, VChip, VCol, VContainer,
    VDivider, VList, VListItem, VMain, VMenu, VProgressLinear, VRow,
    VSelect, VSpacer, VTab, VTable, VTabs, VTextField
  },
  directives: { Ripple },
  locale: { locale: 'ru', messages: { ru } },
  theme: { themes: { light: { colors: { primary: '#3448a0' } } } },
  defaults: {
    VTextField: field,
    VSelect: field,
    VAlert: { variant: 'tonal', icon: false, density: 'compact' },
    VTable: { hover: true, class: 'border rounded' },
    VBtn: { class: 'text-none' }
  }
})

createApp(App).use(router).use(vuetify).mount('#app')
