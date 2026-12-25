import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

export default createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: 'kasumori',
    themes: {
      kasumori: {
        dark: false,
        colors: {
          background: '#FAF8F5',
          surface: '#FFFFFF',
          primary: '#3A4D39',
          secondary: '#4B4843',
          success: '#059669',
          error: '#C25E3E',
          warning: '#C25E3E',
          info: '#75716B',
          'on-surface': '#181A1B',
          'on-background': '#181A1B',
        },
      },
    },
  },
})