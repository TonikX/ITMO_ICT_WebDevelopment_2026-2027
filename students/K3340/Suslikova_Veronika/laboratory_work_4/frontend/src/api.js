import axios from 'axios'
import { reactive } from 'vue'

export const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000' })
export const session = reactive({ me: null })
export const STATUS = { completed: 'Выполнен', in_progress: 'В работе', suspended: 'Приостановлен', accepted: 'Принят', rejected: 'Отклонен' }

api.interceptors.request.use(c => {
  const t = localStorage.getItem('token')
  if (t) c.headers.Authorization = `Token ${t}`
  return c
})
api.interceptors.response.use(r => r, e => {
  if (e.response?.status === 401) { clear(); location.assign('/login') }
  return Promise.reject(e)
})
export function clear() { localStorage.removeItem('token'); session.me = null }
export const errorText = e => e.response ? Object.values(e.response.data).flat().join(' ') : 'Сервер недоступен'
