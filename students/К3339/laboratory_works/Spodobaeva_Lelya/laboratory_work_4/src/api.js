import axios from 'axios'
import { reactive } from 'vue'

const tokenKey = 'library-lab4-token'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8003',
  timeout: 8000,
  headers: { Accept: 'application/json' },
})

export const session = reactive({
  token: sessionStorage.getItem(tokenKey) || '',
  profile: null,
  profileLoading: false,
  profileError: '',
})

export function setToken(token) {
  session.profile = null
  session.profileError = ''
  session.profileLoading = false
  if (token) sessionStorage.setItem(tokenKey, token)
  else sessionStorage.removeItem(tokenKey)
  session.token = token
}

export function tokenConfig(token = session.token) {
  return { headers: { Authorization: 'Token ' + token } }
}

api.interceptors.response.use(undefined, (error) => {
  const sent = error.config?.headers?.Authorization
  if (error.response?.status === 401 && session.token && sent === 'Token ' + session.token) {
    setToken('')
  }
  return Promise.reject(error)
})

export async function refreshProfile() {
  const token = session.token
  if (!token || session.profileLoading) return
  session.profileLoading = true
  session.profileError = ''
  try {
    const { data } = await api.get('/auth/users/me/', tokenConfig(token))
    if (session.token === token) session.profile = data
  } catch (error) {
    if (session.token === token) session.profileError = apiError(error)
  } finally {
    if (session.token === token) session.profileLoading = false
  }
}

const fieldNames = {
  username: 'Логин',
  new_username: 'Новый логин',
  email: 'Электронная почта',
  password: 'Пароль',
  current_password: 'Текущий пароль',
  new_password: 'Новый пароль',
  full_name: 'ФИО',
  title: 'Название',
  publisher: 'Издательство',
  publication_year: 'Год издания',
  section: 'Раздел',
  book_code: 'Шифр',
  author_ids: 'Авторы',
  book: 'Книга',
  inventory_number: 'Инвентарный номер',
  room: 'Зал',
  reason: 'Причина списания',
  lost: 'Утрата',
  card_number: 'Читательский билет',
  passport_number: 'Номер паспорта',
  birth_date: 'Дата рождения',
  address: 'Адрес',
  phone: 'Телефон',
  education: 'Образование',
  has_degree: 'Учёная степень',
  room_number: 'Номер зала',
  name: 'Название зала',
  capacity: 'Вместимость',
  reader: 'Читатель',
  copy: 'Экземпляр',
}

export function apiError(error) {
  const status = error.response?.status
  if (!status) return 'Сервер недоступен. Проверьте подключение и повторите запрос.'
  if (status === 401) return 'Сеанс завершён. Войдите снова.'
  if (status === 403) return 'У вашего аккаунта недостаточно прав.'
  if (status === 404) return 'Запись больше недоступна. Обновите страницу.'
  if (status === 409) return error.response.data?.detail || 'Операция конфликтует с существующими данными.'
  if (status === 400) {
    const data = error.response.data
    if (Array.isArray(data) && data.length) return data.join(' ')
    if (data && typeof data === 'object') {
      const messages = Object.entries(data).map(([field, value]) => {
        const message = (Array.isArray(value) ? value : [value]).join(' ')
        return fieldNames[field] ? fieldNames[field] + ' — ' + message : message
      })
      if (messages.length) return messages.join(' ')
    }
    return 'Проверьте введённые данные.'
  }
  return 'Сервер не смог выполнить запрос. Попробуйте ещё раз.'
}
