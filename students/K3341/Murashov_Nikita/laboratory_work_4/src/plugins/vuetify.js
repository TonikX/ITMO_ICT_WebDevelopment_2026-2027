/**
 * Конфигурация Vuetify 3: русская локализация, цветовая схема
 * библиотечной системы и единые настройки полей ввода и карточек.
 */
import '@mdi/font/css/materialdesignicons.css'
import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import { ru } from 'vuetify/locale'

const libraryTheme = {
  dark: false,
  colors: {
    primary: '#1E3A5F',
    secondary: '#4A6FA5',
    accent: '#B7791F',
    background: '#F5F7FA',
    surface: '#FFFFFF',
    info: '#2563EB',
    success: '#2E7D32',
    warning: '#D97706',
    error: '#C62828',
  },
}

export default createVuetify({
  locale: {
    locale: 'ru',
    fallback: 'en',
    messages: { ru },
  },
  theme: {
    defaultTheme: 'libraryTheme',
    themes: {
      libraryTheme,
    },
  },
  defaults: {
    VCard: {
      elevation: 1,
      rounded: 'lg',
    },
    VBtn: {
      rounded: 'md',
    },
    VTextField: {
      variant: 'outlined',
      density: 'comfortable',
      color: 'primary',
    },
    VSelect: {
      variant: 'outlined',
      density: 'comfortable',
      color: 'primary',
    },
    VAutocomplete: {
      variant: 'outlined',
      density: 'comfortable',
      color: 'primary',
    },
    VTextarea: {
      variant: 'outlined',
      density: 'comfortable',
      color: 'primary',
    },
  },
})
