import {createApp} from 'vue'
import {createRouter, createWebHashHistory} from 'vue-router'
import 'bootstrap/dist/css/bootstrap.min.css'
import './style.css'
import App from './App.vue'
import Records from './Records.vue'
import Reports from './Reports.vue'
import Account from './Account.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {path: '/:section(books|rooms|readers|loans)', component: Records, props: true},
    {path: '/reports', component: Reports},
    {path: '/account', component: Account},
    {path: '/:pathMatch(.*)*', redirect: '/books'}
  ]
})
createApp(App).use(router).mount('#app')
