import {createApp} from 'vue'
import {createRouter,createWebHistory} from 'vue-router'
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import {createVuetify} from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import {ru} from 'vuetify/locale'
import App from './App.vue'
import Account from './Account.vue'
import Directory from './Directory.vue'
import Journal from './Journal.vue'
import Reports from './Reports.vue'
import './style.css'

const router=createRouter({history:createWebHistory(),routes:[
  {path:'/hi',component:()=>import('@/components/Hello.vue')},
  {path:'/warriors',component:()=>import('@/views/Warriors.vue')},
  {path:'/',redirect:'/lessons'},
  {path:'/account',component:Account},
  {path:'/grades',component:Journal},
  {path:'/reports',component:Reports},
  {path:'/:kind(groups|students|teachers|subjects|assignments|rooms|semesters|lessons)',component:Directory,props:true},
  {path:'/:unknown(.*)*',redirect:'/'}
]})
const vuetify=createVuetify({components,directives,locale:{locale:'ru',messages:{ru}},
  theme:{themes:{light:{colors:{primary:'#2355b0',secondary:'#106c69',background:'#f3f6fa'}}}},
  defaults:{VTextField:{variant:'outlined',density:'comfortable',hideDetails:'auto'},
    VSelect:{variant:'outlined',density:'comfortable',hideDetails:'auto'},
    VBtn:{rounded:'lg',elevation:0}}})
createApp(App).use(router).use(vuetify).mount('#app')

