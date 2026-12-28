import axios from 'axios'
import { reactive } from 'vue'

export const session = reactive({ token: sessionStorage.getItem('token'), user: null, notice: '' })
export function setToken(token) {
  session.user = null
  session.token = token
  if (token) sessionStorage.setItem('token', token)
  else sessionStorage.removeItem('token')
}
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 15000
})
api.interceptors.request.use(config => {
  if (session.token) config.headers.Authorization = 'Token ' + session.token
  return config
})
api.interceptors.response.use(response => response.data, error => {
  if (error.response?.status === 401 && session.token &&
      error.config.headers.Authorization === 'Token ' + session.token) {
    setToken(null)
    session.notice = 'Сессия истекла. Войдите снова.'
  }
  return Promise.reject(error)
})
export function message(error) {
  if (!error.response) return 'Нет связи с сервером. Проверьте запуск Django и подключение.'
  const { status, data } = error.response
  if (status >= 500) return 'Ошибка сервера. Обновите страницу и проверьте результат операции.'
  if (typeof data === 'string') return 'Ошибка запроса (' + status + ')'
  const labels = { username:'Логин', password:'Пароль', current_password:'Текущий пароль',
    new_password:'Новый пароль', ticket_number:'Билет', passport:'Паспорт', cipher:'Шифр',
    inventory_number:'Инвентарный номер', hall_number:'Номер зала', email:'Почта' }
  return Object.entries(data).map(([k,v]) => (labels[k] ? labels[k]+': ' : '') +
    (Array.isArray(v) ? v.join(' ') : v)).join(' ')
}
