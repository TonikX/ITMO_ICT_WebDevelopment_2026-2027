import 'vuetify/styles'
import { createVuetify } from 'vuetify'
import { VApp, VBtn, VCard, VTextField } from 'vuetify/components'

export default createVuetify({
    components: { VApp, VBtn, VCard, VTextField },
    theme: {
        defaultTheme: 'clinicDark',
        themes: {
            clinicDark: {
                dark: true,
                colors: {
                    background: '#101014',
                    surface: '#191920',
                    primary: '#6D28D9',
                    secondary: '#C4B5FD',
                    'on-background': '#F4F4F7',
                    'on-surface': '#F4F4F7',
                    'on-primary': '#FFFFFF',
                },
            },
        },
    },
})