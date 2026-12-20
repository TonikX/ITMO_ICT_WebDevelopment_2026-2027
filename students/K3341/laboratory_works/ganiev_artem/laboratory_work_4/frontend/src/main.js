import { createApp } from 'vue';
import { createVuetify } from 'vuetify';
import { VAlert } from 'vuetify/components/VAlert';
import { VApp } from 'vuetify/components/VApp';
import { VBtn } from 'vuetify/components/VBtn';
import 'vuetify/styles';
import './style.css';
import App from './App.vue';

const vuetify = createVuetify({
    components: { VAlert, VApp, VBtn },
    theme: {
        defaultTheme: 'campus',
        themes: { campus: { dark: false, colors: { primary: '#8d3c28', background: '#f8f8f6' } } },
    },
});

createApp(App).use(vuetify).mount('#app');
