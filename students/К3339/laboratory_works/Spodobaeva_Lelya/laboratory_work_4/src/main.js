import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { ru } from 'vuetify/locale'
import {
  VAlert, VApp, VAppBar, VAppBarNavIcon, VAvatar, VBtn, VCard, VCardActions,
  VCardText, VCardTitle, VCol, VForm, VIcon, VList,
  VListItem, VMain, VNavigationDrawer, VProgressLinear, VRow, VTextField,
} from 'vuetify/components'
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'
import './library.css'
import App from './App.vue'
import router from './router.js'

const vuetify = createVuetify({
  components: {
    VAlert, VApp, VAppBar, VAppBarNavIcon, VAvatar, VBtn, VCard, VCardActions,
    VCardText, VCardTitle, VCol, VForm, VIcon, VList,
    VListItem, VMain, VNavigationDrawer, VProgressLinear, VRow, VTextField,
  },
  locale: { locale: 'ru', messages: { ru } },
  theme: {
    defaultTheme: 'libraryLight',
    themes: {
      libraryLight: {
        dark: false,
        colors: { background: '#f4f6f5', surface: '#ffffff', primary: '#285849', error: '#9a352d' },
      },
    },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
