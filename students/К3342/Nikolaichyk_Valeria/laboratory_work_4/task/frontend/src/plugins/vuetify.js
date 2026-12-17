import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'

import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

export default createVuetify({
    components,
    directives,

    theme: {
        defaultTheme: 'zooTheme',
        themes: {
            zooTheme: {
                dark: false,
                colors: {
                    primary: '#2E7D32',
                    secondary: '#795548',
                    background: '#F1F5EF',
                    surface: '#FFFFFF',
                    error: '#D32F2F',
                    success: '#388E3C',
                }
            }
        }
    }
})