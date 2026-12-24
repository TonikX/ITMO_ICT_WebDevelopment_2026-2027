import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import vuetify from './plugins/vuetify'
import { setUnauthorizedHandler } from './api/client'
import { useAuth } from './stores/auth'

const app = createApp(App)

setUnauthorizedHandler(() => {
  const { resetLocalAuth } = useAuth()
  resetLocalAuth()
  if (router.currentRoute.value.name !== 'login') {
    router.push({ name: 'login' })
  }
})

app.use(router)
app.use(vuetify)
app.mount('#app')