import axios from 'axios'

export const TOKEN_KEY = 'poultry_token'
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Один экземпляр axios на всё приложение: адрес сервера ЛР3 и токен Djoser.
export const http = axios.create({ baseURL: API_URL })

http.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

// Обработчик 401 задаёт хранилище авторизации: при истёкшем токене — выход и переход ко входу.
let onUnauthorized = null
export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler
}

http.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && onUnauthorized) {
      onUnauthorized()
    }
    return Promise.reject(error)
  },
)

// Загружает все страницы списка DRF (PageNumberPagination, по 50 записей).
export async function fetchAll(url, params = {}) {
  const items = []
  let page = 1
  for (;;) {
    const { data } = await http.get(url, { params: { ...params, page } })
    if (Array.isArray(data)) return data
    items.push(...data.results)
    if (!data.next) return items
    page += 1
  }
}

// Превращает ответ DRF с ошибкой в читаемый текст.
export function errorText(error) {
  if (!error.response) {
    return 'Сервер недоступен. Проверьте, что backend запущен и CORS настроен.'
  }
  const data = error.response.data
  if (typeof data === 'string') {
    return `Ошибка ${error.response.status}`
  }
  const flatten = (value) => {
    if (Array.isArray(value)) return value.map(flatten).join(' ')
    if (value && typeof value === 'object') {
      return Object.entries(value)
        .map(([key, item]) =>
          key === 'detail' || key === 'non_field_errors' ? flatten(item) : `${key}: ${flatten(item)}`,
        )
        .join('; ')
    }
    return String(value)
  }
  return flatten(data) || `Ошибка ${error.response.status}`
}
