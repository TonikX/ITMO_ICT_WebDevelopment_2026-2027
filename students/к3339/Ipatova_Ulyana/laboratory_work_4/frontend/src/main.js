import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import { connectAuth } from './api/client.js'
import router from './router/index.js'
import vuetify from './plugins/vuetify.js'
import { useAuthStore } from './stores/auth.js'
import { useNotificationStore } from './stores/notification.js'
import './styles/main.css'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(vuetify)

const auth = useAuthStore(pinia)
const notification = useNotificationStore(pinia)

connectAuth(auth, function onSessionExpired() {
  notification.showError('Сеанс завершён. Войдите в систему ещё раз.')

  if (router.currentRoute.value.meta.requiresAuth) {
    router.replace('/login')
  }
})

app.use(router)
app.mount('#app')
