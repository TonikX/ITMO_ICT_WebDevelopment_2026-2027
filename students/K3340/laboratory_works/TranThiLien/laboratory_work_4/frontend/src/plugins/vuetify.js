import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'

import { createVuetify } from 'vuetify'
import { ru } from 'vuetify/locale'

export default createVuetify({
  locale: {
    locale: 'ru',
    messages: { ru },
  },
  theme: {
    defaultTheme: 'library',
    themes: {
      library: {
        dark: false,
        colors: {
          primary: '#2E5E4E',
          secondary: '#8A6D3B',
          accent: '#C9A227',
          background: '#F6F4EF',
          surface: '#FFFFFF',
          error: '#B3261E',
          warning: '#B26A00',
          info: '#2F6690',
          success: '#2E7D32',
        },
      },
    },
  },
  defaults: {
    VTextField: { variant: 'outlined', density: 'comfortable' },
    VSelect: { variant: 'outlined', density: 'comfortable' },
    VAutocomplete: { variant: 'outlined', density: 'comfortable' },
    VCard: { rounded: 'lg' },
    VBtn: { rounded: 'lg' },
  },
})
