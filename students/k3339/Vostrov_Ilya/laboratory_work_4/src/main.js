import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import { VBtn, VSnackbar, VProgressLinear } from 'vuetify/components'
import 'vuetify/styles'
import '@fontsource-variable/manrope'
import './style.css'
import App from './App.vue'
import Account from './Account.vue'
import Desk from './Desk.vue'
import Reports from './Reports.vue'
import { session, restore } from './api'
const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/:section(login|register|profile)', component: Account },
    {
      path: '/:section(books|authors|readers|loans|movements|halls)',
      component: Desk,
    },
    { path: '/:section(analytics|reports)', component: Reports },
    { path: '/:pathMatch(.*)*', redirect: '/login' },
  ],
})
router.beforeEach((to) => {
  const s = to.params.section
  if (session.user && ['login', 'register'].includes(s))
    return session.user.is_employee ? '/loans' : '/profile'
  if (!session.user && !['login', 'register', 'books'].includes(s))
    return '/login'
  if (
    session.user &&
    !session.user.is_employee &&
    !['profile', 'books'].includes(s)
  )
    return '/profile'
})
async function start() {
  await restore()
  createApp(App)
    .use(router)
    .use(
      createVuetify({
        components: { VBtn, VSnackbar, VProgressLinear },
        defaults: {
          VBtn: { variant: 'flat', color: '#14594f', rounded: 'lg' },
        },
      }),
    )
    .mount('#app')
}
start()
