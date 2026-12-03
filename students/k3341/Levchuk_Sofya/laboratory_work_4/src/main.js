import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { ru } from 'vuetify/locale'
import {
  VAlert, VApp, VAppBar, VAppBarNavIcon, VAppBarTitle, VAutocomplete,
  VBtn, VCard, VChip, VCol, VContainer, VDataTable, VDialog, VDivider,
  VForm, VIcon, VList, VListItem, VMain, VNavigationDrawer,
  VProgressLinear, VRow, VSelect, VSpacer, VTab, VTabs, VTextField, VTextarea,
} from 'vuetify/components'
import '@fontsource/roboto/cyrillic-400.css'
import '@fontsource/roboto/cyrillic-500.css'
import '@fontsource/roboto/cyrillic-700.css'
import '@fontsource/roboto/latin-400.css'
import '@fontsource/roboto/latin-500.css'
import '@fontsource/roboto/latin-700.css'
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'
import './style.css'
import App from './App.vue'
import router from './router'

const vuetify = createVuetify({
  components: {
    VAlert, VApp, VAppBar, VAppBarNavIcon, VAppBarTitle, VAutocomplete,
    VBtn, VCard, VChip, VCol, VContainer, VDataTable, VDialog, VDivider,
    VForm, VIcon, VList, VListItem, VMain, VNavigationDrawer,
    VProgressLinear, VRow, VSelect, VSpacer, VTab, VTabs, VTextField, VTextarea,
  },
  locale: { locale: 'ru', messages: { ru } },
  theme: {
    defaultTheme: 'insurance',
    themes: {
      insurance: {
        dark: false,
        colors: {
          primary: '#286347',
          secondary: '#527064',
          background: '#F4F6F3',
          surface: '#FFFFFF',
        },
      },
    },
  },
  defaults: {
    VTextField: { variant: 'outlined', density: 'comfortable' },
    VSelect: { variant: 'outlined', density: 'comfortable' },
    VAutocomplete: { variant: 'outlined', density: 'comfortable' },
    VBtn: { style: 'text-transform: none; letter-spacing: normal' },
    VCard: { rounded: 'lg', elevation: 0, border: true },
    VDataTable: { itemsPerPage: 10, noDataText: 'Нет данных' },
  },
})

createApp(App).use(vuetify).use(router).mount('#app')
