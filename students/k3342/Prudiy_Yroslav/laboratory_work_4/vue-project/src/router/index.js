import { createRouter, createWebHistory } from 'vue-router'
import { session } from '../api'
const Account = () => import('../views/Account.vue')
const Home = () => import('../views/Home.vue')
const Catalog = () => import('../views/Catalog.vue')
const Reports = () => import('../views/Reports.vue')

export const menu = [
  ['home','Главная','view-dashboard-outline',Home],
  ['books','Книги и авторы','book-open-page-variant-outline',Catalog],
  ['copies','Экземпляры','bookshelf',Catalog],
  ['readers','Читатели','account-group-outline',Catalog],
  ['halls','Читальные залы','floor-plan',Catalog],
  ['loans','Выдача и возврат','swap-horizontal',Catalog],
  ['analytics','Аналитика','chart-box-outline',Reports],
  ['monthly','Месячный отчёт','calendar-month-outline',Reports],
  ['profile','Личный кабинет','account-circle-outline',Account]
]
const routes = menu.map(([name,title,icon,component]) => ({
  path: name === 'home' ? '/' : '/' + name, name, component, meta: { title, icon }
}))
routes.push(
  { path:'/login', name:'login', component:Account, meta:{ public:true, title:'Вход' } },
  { path:'/register', name:'register', component:Account, meta:{ public:true, title:'Регистрация' } },
  { path:'/hi', component:() => import('../components/Hello.vue'), meta:{ public:true } },
  { path:'/:pathMatch(.*)*', redirect:'/' }
)
const router = createRouter({ history:createWebHistory(import.meta.env.BASE_URL), routes,
  scrollBehavior: () => ({ top:0 }) })
router.beforeEach(to => {
  if (!to.meta.public && !session.token) return { name:'login', query:{ next:to.fullPath } }
  if (session.token && ['login','register'].includes(to.name)) return '/'
})
router.afterEach(to => { document.title = to.meta.title || 'Практика' })
export default router
