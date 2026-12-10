import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import { VApp, VMain, VBtn } from 'vuetify/components'
import 'vuetify/styles'
import './style.css'
import App from './App.vue'
import AccountForm from './views/AccountForm.vue'
import Profile from './views/Profile.vue'
import Hello from './views/Hello.vue'
import Warriors from './views/Warriors.vue'
import Rooms from './views/Rooms.vue'
import Guests from './views/Guests.vue'
import Staff from './views/Staff.vue'
import Quarter from './views/Quarter.vue'
import { session, restoreSession, errorMessage } from './session.js'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      redirect: () => (session.user?.is_staff ? '/rooms' : session.user ? '/profile' : '/login'),
    },
    { path: '/rooms', component: Rooms, meta: { staff: true } },
    { path: '/guests', component: Guests, meta: { staff: true } },
    { path: '/staff', component: Staff, meta: { staff: true } },
    { path: '/quarter', component: Quarter, meta: { staff: true } },
    { path: '/login', component: AccountForm, props: { register: false } },
    { path: '/register', component: AccountForm, props: { register: true } },
    { path: '/profile', component: Profile },
    { path: '/hi', component: Hello },
    { path: '/warriors', component: Warriors },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach((to) => {
  if (to.meta.staff && !session.user?.is_staff) return session.user ? '/profile' : '/login'
})

async function start() {
  let startupError = ''
  try {
    await restoreSession()
  } catch (error) {
    startupError = errorMessage(error)
  }
  const ui = createVuetify({ components: { VApp, VMain, VBtn } })
  createApp(App, { startupError }).use(router).use(ui).mount('#app')
}
start()
