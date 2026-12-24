import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import {
  VApp,
  VTextField,
  VBtn,
  VSelect,
  VDialog,
  VSnackbar,
  VAlert,
  VProgressLinear,
  VAutocomplete,
} from 'vuetify/components'
import { Ripple } from 'vuetify/directives'
import { ru } from 'vuetify/locale'
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import './theme.css'
import App from './App.vue'

const fields = {
  variant: 'outlined',
  density: 'comfortable',
  hideDetails: 'auto',
  color: 'primary',
}
const vuetify = createVuetify({
  components: {
    VApp,
    VTextField,
    VBtn,
    VSelect,
    VDialog,
    VSnackbar,
    VAlert,
    VProgressLinear,
    VAutocomplete,
  },
  directives: { Ripple },
  locale: { locale: 'ru', messages: { ru } },
  defaults: {
    VBtn: { variant: 'flat', rounded: 'lg', height: 42 },
    VSelect: fields,
    VTextField: fields,
    VAutocomplete: fields,
  },
  theme: {
    themes: { light: { colors: { primary: '#116356', secondary: '#dfede9', error: '#a63838' } } },
  },
})
createApp(App).use(vuetify).mount('#app')
