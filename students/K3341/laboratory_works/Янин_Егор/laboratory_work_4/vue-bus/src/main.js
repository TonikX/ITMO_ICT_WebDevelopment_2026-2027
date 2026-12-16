import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(createPinia())
app.use(router)

window.addEventListener('auth:expired', () => {
  router.replace({ name: 'AuthView' })
})

app.mount('#app')
