import axios from 'axios'

const configuredBase = import.meta.env?.VITE_API_URL || 'http://127.0.0.1:8000/api/'
const baseURL = new URL(configuredBase)
if (baseURL.username || baseURL.password || baseURL.search || baseURL.hash || !['https:', 'http:'].includes(baseURL.protocol)) {
  throw new Error('VITE_API_URL должен быть URL API без учётных данных, параметров и фрагмента.')
}
baseURL.pathname = baseURL.pathname.replace(/\/?$/, '/')

let token = ''
let onUnauthorized = () => {}
export function configureSession(nextToken, notifyUnauthorized = () => {}) {
  token = nextToken
  onUnauthorized = notifyUnauthorized
}

export const api = axios.create({ baseURL: baseURL.href, timeout: 12000 })
api.interceptors.request.use(config => {
  const cleanPath = String(config.url).replace(/^\/+/, '')
  const target = new URL(cleanPath, baseURL)
  if (target.origin !== baseURL.origin || !target.pathname.startsWith(baseURL.pathname)) {
    throw new Error('Недопустимый адрес API.')
  }
  if (token && !config.anonymous) config.headers.set('Authorization', 'Token ' + token)
  return config
})
api.interceptors.response.use(undefined, error => {
  if (error.response?.status === 401 && error.config?.headers?.get('Authorization') === 'Token ' + token && token) {
    onUnauthorized()
  }
  return Promise.reject(error)
})

export async function list(path) {
  const items = []
  const visited = new Set()
  let page = path
  while (page) {
    if (visited.has(page)) throw new Error('Сервер повторил адрес страницы списка.')
    visited.add(page)
    const { data } = await api.get(page)
    if (Array.isArray(data)) return data
    if (!Array.isArray(data?.results)) throw new Error('Сервер вернул неизвестный формат списка.')
    items.push(...data.results)
    if (!data.next) break
    const next = new URL(data.next, new URL(page, baseURL))
    if (next.origin !== baseURL.origin || !next.pathname.startsWith(baseURL.pathname)) {
      throw new Error('Сервер вернул недопустимый адрес следующей страницы.')
    }
    page = next.pathname.slice(baseURL.pathname.length) + next.search
  }
  return items
}

export async function get(path, params) {
  return (await api.get(path, { params })).data
}

export async function save(method, path, body, options) {
  return (await api.request({ method, url: path, data: body, ...options })).data
}

export function messageForError(error, labels = {}) {
  const status = error.response?.status
  const body = error.response?.data
  if (status === 401) return 'Сеанс завершён или учётные данные неверны. Войдите в систему.'
  if (status === 403) return 'Доступ к операции запрещён. Для работы с библиотекой нужна роль Librarians.'
  if (status === 404) return 'Запись или маршрут API не найдены. Обновите список.'
  if (status === 400 && body && typeof body === 'object') {
    return Object.entries(body).map(([field, value]) => {
      const prefix = ['detail', 'non_field_errors'].includes(field) ? '' : (labels[field] || field) + ' — '
      return prefix + (Array.isArray(value) ? value.join(' ') : typeof value === 'string' ? value : JSON.stringify(value))
    }).join('\n')
  }
  if (status) return 'Ошибка сервера (HTTP ' + status + '). Повторите попытку.'
  return error.config ? 'Сервер недоступен. Проверьте подключение и адрес API.' : error.message
}
