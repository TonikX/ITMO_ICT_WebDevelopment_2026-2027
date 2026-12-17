import { createRouter, createWebHistory } from 'vue-router'
import { user } from '../api'
import Login from '../views/Login.vue'
import Profile from '../views/Profile.vue'
import Home from '../views/Home.vue'
import Records from '../views/Records.vue'
import Reports from '../views/Reports.vue'
import Warriors from '../views/Warriors.vue'
import Hello from '../components/Hello.vue'

export const groups = [
  ['products','manufacturers','product-types','units'],
  ['sessions','lots'],
  ['deals','broker-payments','manufacturer-payments'],
  ['brokers','offices','contributions']
]
const routes = [
  { path: '/login', component: Login },
  { path: '/register', component: Login },
  { path: '/profile', component: Profile },
  { path: '/', component: Home },
  { path: '/reports', component: Reports },
  ...groups.flat().map(name => ({ path: '/' + name, component: Records, props: { name } })),
  { path: '/hi', component: Hello },
  { path: '/warriors', component: Warriors },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]
const router = createRouter({ history: createWebHistory(), routes })
router.beforeEach(to => {
  if (['/hi','/warriors'].includes(to.path)) return true
  if (['/login','/register'].includes(to.path)) return user.value ? '/' : true
  if (!user.value) return '/login'
  if (to.path !== '/profile' && !user.value.is_staff) return '/profile'
  return true
})
export default router
