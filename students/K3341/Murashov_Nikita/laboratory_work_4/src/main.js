/**
 * Точка входа SPA-приложения ИС «Библиотека».
 * Подключает Pinia (состояние), Vue Router (маршрутизация) и Vuetify (UI-компоненты).
 */
import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import vuetify from './plugins/vuetify'

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(vuetify)

app.mount('#app')
