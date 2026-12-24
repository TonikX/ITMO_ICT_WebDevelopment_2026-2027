import axios from 'axios'
import { ref } from 'vue'

export const user = ref(null)
export const message = ref('')
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8015/api/',
  timeout: 12000
})

api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('clubToken')
  if (token) config.headers.Authorization = 'Token ' + token
  return config
})

export function clearUser() {
  sessionStorage.removeItem('clubToken')
  user.value = null
}

api.interceptors.response.use(response => response, error => {
  if (error.response?.status === 401 && sessionStorage.getItem('clubToken')) {
    clearUser()
    message.value = 'Срок действия сеанса истек. Войдите снова.'
  }
  return Promise.reject(error)
})

export async function read(path, params) {
  const response = await api.get(path, { params })
  return response.data
}

export async function currentUser() {
  user.value = await read('auth/users/me/')
}

export async function logout() {
  try {
    await api.post('auth/token/logout/')
  } catch {
    message.value = 'Сеанс закрыт на этом устройстве. Сервер не подтвердил отзыв токена.'
  } finally {
    clearUser()
  }
}

const fieldNames = {
  username: 'Логин', email: 'Почта', password: 'Пароль', new_password: 'Новый пароль',
  current_password: 'Текущий пароль', name: 'Название', club: 'Клуб', user: 'Аккаунт',
  full_name: 'ФИО', country: 'Страна', phone: 'Телефон', region: 'Район',
  city: 'Город', height_m: 'Высота', address: 'Адрес', contact_person: 'Контактное лицо',
  mountain: 'Вершина', section: 'Отделение', route_description: 'Маршрут',
  planned_start: 'Старт по плану', planned_end: 'Возвращение по плану',
  actual_start: 'Старт', actual_end: 'Возвращение', participants: 'Участники',
  climbers: 'Состав', leader: 'Руководитель', group_note: 'Пояснение',
  incident_description: 'Подробности', incident_type: 'Происшествие',
  start: 'Начало периода', end: 'Конец периода'
}

function detailsText(value) {
  if (Array.isArray(value)) return value.map(detailsText).filter(Boolean).join(' ')
  if (value && typeof value === 'object') {
    return Object.entries(value).map(([field, detail]) => {
      const prefix = fieldNames[field] ? fieldNames[field] + '. ' : ''
      return prefix + detailsText(detail)
    }).join(' ')
  }
  return String(value || '')
}

export function errorText(error) {
  if (!error.response) return error.isAxiosError
    ? 'Нет связи с сервером. Проверьте запуск ЛР3 и повторите запрос.'
    : error.message
  const { status, data } = error.response
  if (status >= 500) return 'Сервер не смог обработать запрос. Повторите попытку позже.'
  if (status === 403) return 'Для этого действия недостаточно прав.'
  if (status === 404) return 'Запись не найдена. Обновите список.'
  if (!data || typeof data !== 'object') return 'Не удалось выполнить запрос.'
  return detailsText(data) || 'Проверьте заполнение формы.'
}
