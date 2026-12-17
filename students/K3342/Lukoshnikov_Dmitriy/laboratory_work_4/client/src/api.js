import axios from 'axios'
import { reactive, ref } from 'vue'

export const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || (import.meta.env.DEV ? 'http://127.0.0.1:8000/' : '/'), timeout: 12000 })
export const user = ref(null)
export const notice = ref('')
export const failure = ref('')
export const busy = ref(false)
export const path = 'api/exchange/'
export const tables = ['offices','brokers','sessions','product-types','units','manufacturers','products','lots','lot-items','deals','contributions','broker-payments','manufacturer-payments']
export const db = reactive(Object.fromEntries(tables.map(t => [t, []])))
export const find = (t,id) => db[t].find(x => x.id === id) || {}
export const date = d => d ? d.split('-').reverse().join('.') : '—'
export const num = n => Number(n).toLocaleString('ru-RU', { maximumFractionDigits: 3 })
export const money = n => Number(n).toLocaleString('ru-RU',{maximumFractionDigits:2}) + ' ₽'
export const today = () => new Date().toLocaleDateString('sv-SE')
export const items = id => db['lot-items'].filter(x => x.lot === id)
export const value = id => items(id).reduce((sum,x) => sum + Math.round(Math.round(x.quantity * 1000) * Math.round(x.unit_price * 100) / 1000),0) / 100
export const available = () => db.lots.filter(l => l.status === 'offered' && items(l.id).length)

export function errorText(e) {
  if (!e.response) return 'Нет связи с Django. Проверьте запуск сервера.'
  const data = e.response.data
  if (typeof data !== 'object' || !data) return 'Ошибка сервера ' + e.response.status
  const fields = {username:'Логин',email:'Почта',password:'Пароль',new_password:'Новый пароль',current_password:'Текущий пароль',code:'Код',quantity:'Количество',unit_price:'Цена',monthly_fee:'Взнос',lot:'Партия',inn:'ИНН'}
  return Object.entries(data).map(([k,v]) => (fields[k] ? fields[k] + ': ' : '') + (Array.isArray(v) ? v.join(' ') : v)).join(' ')
}

export function forget() {
  sessionStorage.removeItem('token')
  user.value = null
  for (const t of tables) db[t] = []
  failure.value = ''
}

api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('token')
  if (token) config.headers.Authorization = 'Token ' + token
  return config
})

api.interceptors.response.use(r => r, e => {
  if (e.response?.status === 401 && sessionStorage.getItem('token')) {
    forget()
    location.replace('/login')
  }
  return Promise.reject(e)
})

export async function refresh() {
  if (!user.value?.is_staff) return
  busy.value = true
  failure.value = ''
  try {
    const results = await Promise.all(tables.map(t => api.get(path + t + '/')))
    if (user.value?.is_staff) tables.forEach((t,i) => db[t] = results[i].data.results || results[i].data)
  } catch (e) {
    failure.value = errorText(e)
  } finally {
    busy.value = false
  }
}

export async function restore() {
  if (!sessionStorage.getItem('token')) return
  try {
    user.value = (await api.get('auth/users/me/')).data
    await refresh()
  } catch (e) {
    forget()
    notice.value = errorText(e)
  }
}
