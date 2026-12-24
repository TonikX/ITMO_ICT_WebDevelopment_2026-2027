import { createApp, h } from 'vue'
import { createVuetify, type IconSet } from 'vuetify'
import {
  VAlert,
  VApp,
  VBtn,
  VBtnToggle,
  VCard,
  VCardActions,
  VCardText,
  VCardTitle,
  VCheckbox,
  VDialog,
  VForm,
  VMain,
  VProgressCircular,
  VSelect,
  VSheet,
  VSnackbar,
  VSpacer,
  VTable,
  VTextarea,
  VTextField,
} from 'vuetify/components'
import { ru } from 'vuetify/locale'
import 'vuetify/styles'
import '@/assets/main.css'
import App from './App.vue'
import router from './router'

const SYMBOLS: Record<string, string> = {
  down: '⌄',
  close: '×',
  checked: '✓',
  unchecked: '',
  mixed: '−',
}
const textIcons: IconSet = {
  component: (props) => {
    const name = typeof props.icon === 'string' ? props.icon : ''
    return h(
      props.tag,
      { class: 'app-icon app-icon-' + name, 'aria-hidden': 'true' },
      SYMBOLS[name],
    )
  },
}
const vuetify = createVuetify({
  components: {
    VAlert,
    VApp,
    VBtn,
    VBtnToggle,
    VCard,
    VCardActions,
    VCardText,
    VCardTitle,
    VCheckbox,
    VDialog,
    VForm,
    VMain,
    VProgressCircular,
    VSelect,
    VSheet,
    VSnackbar,
    VSpacer,
    VTable,
    VTextarea,
    VTextField,
  },
  locale: { locale: 'ru', messages: { ru } },
  theme: {
    defaultTheme: 'printShop',
    themes: {
      printShop: {
        dark: false,
        colors: {
          background: '#f6f5f0',
          surface: '#fffefa',
          primary: '#235945',
          secondary: '#a44a2c',
          success: '#235945',
          error: '#a63431',
          'on-background': '#202823',
          'on-surface': '#202823',
          'on-primary': '#ffffff',
        },
      },
    },
  },
  icons: {
    defaultSet: 'text',
    sets: { text: textIcons },
    aliases: {
      dropdown: 'down',
      clear: 'close',
      close: 'close',
      checkboxOn: 'checked',
      checkboxOff: 'unchecked',
      checkboxIndeterminate: 'mixed',
    },
  },
  defaults: {
    VBtn: { rounded: 'lg' },
    VTextField: { variant: 'outlined', density: 'compact' },
    VTextarea: { variant: 'outlined', density: 'compact' },
    VSelect: { variant: 'outlined', density: 'compact' },
    VCheckbox: { density: 'compact', color: 'primary' },
    VCard: { rounded: 'lg' },
  },
})

createApp(App).use(router).use(vuetify).mount('#app')
