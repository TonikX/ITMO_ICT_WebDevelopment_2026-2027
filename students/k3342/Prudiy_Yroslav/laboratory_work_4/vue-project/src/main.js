import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { VAlert, VApp, VAppBar, VAppBarNavIcon, VAutocomplete, VBtn, VCard, VCardActions, VCardText, VCardTitle, VChip, VDataTable, VDialog, VIcon, VList, VListItem, VMain, VMenu, VNavigationDrawer, VProgressLinear, VSelect, VSnackbar, VSpacer, VTab, VTable, VTabs, VTextField } from 'vuetify/components'
import * as directives from 'vuetify/directives'
import { ru } from 'vuetify/locale'
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import './assets/main.css'
import App from './App.vue'
import router from './router'

const vuetify = createVuetify({
  components: { VAlert, VApp, VAppBar, VAppBarNavIcon, VAutocomplete, VBtn, VCard, VCardActions, VCardText, VCardTitle, VChip, VDataTable, VDialog, VIcon, VList, VListItem, VMain, VMenu, VNavigationDrawer, VProgressLinear, VSelect, VSnackbar, VSpacer, VTab, VTable, VTabs, VTextField }, directives,
  locale: { locale: 'ru', messages: { ru } },
  theme: { themes: { light: { colors: {
    primary: '#284f80', background: '#f5f6f9', 'on-surface': '#192d47'
  } } } },
  defaults: {
    VBtn: { variant: 'flat', rounded: 'lg' },
    VCard: { elevation: 0, rounded: 'lg' },
    VTextField: { variant: 'outlined', density: 'comfortable', hideDetails: 'auto' },
    VAutocomplete: { variant: 'outlined', density: 'comfortable', hideDetails: 'auto' }
  }
})
createApp(App).use(router).use(vuetify).mount('#app')
