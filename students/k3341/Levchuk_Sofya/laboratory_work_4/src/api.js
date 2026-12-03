import axios from 'axios'

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',
  timeout: 15000,
})

http.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('insurance_token')
  if (token) config.headers.Authorization = `Token ${token}`
  return config
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && sessionStorage.getItem('insurance_token')) {
      sessionStorage.removeItem('insurance_token')
      window.dispatchEvent(new Event('auth-expired'))
    }
    return Promise.reject(error)
  },
)

export async function list(resource) {
  const { data } = await http.get(`/api/${resource}/`)
  return data
}

export async function save(resource, values, id) {
  if (id) return http.patch(`/api/${resource}/${id}/`, values)
  return http.post(`/api/${resource}/`, values)
}

const fieldNames = {
  username: 'Логин', email: 'Почта', password: 'Пароль',
  current_password: 'Текущий пароль', new_password: 'Новый пароль',
  new_username: 'Новый логин', non_field_errors: 'Ошибка', detail: 'Ошибка',
}

export function errorText(error) {
  if (!error.response) return 'Не удалось связаться с сервером. Проверь запуск Django.'
  const data = error.response.data
  if (typeof data !== 'object' || data === null) return 'Ошибка сервера. Попробуй еще раз.'
  return Object.entries(data).map(([field, message]) => {
    return `${fieldNames[field] || field}: ${[].concat(message).join(' ')}`
  }).join('\n')
}

export function fullName(person) {
  if (!person) return ''
  return [person.last_name, person.first_name, person.middle_name].filter(Boolean).join(' ')
}

export function money(value) {
  if (value === null || value === undefined) return '-'
  return new Intl.NumberFormat('ru-RU', {
    style: 'currency', currency: 'RUB',
  }).format(Number(value))
}

export function dateText(value) {
  if (!value) return '-'
  return value.split('-').reverse().join('.')
}
