import axios from 'axios'
import { reactive } from 'vue'
export const session = reactive({ user: null, message: '', busy: 0 })
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1/',
  timeout: 20000,
})
api.interceptors.request.use((config) => {
  session.busy++
  if (sessionStorage.token)
    config.headers.Authorization = 'Token ' + sessionStorage.token
  return config
})
export function clear() {
  sessionStorage.removeItem('token')
  session.user = null
  location.hash = '/login'
}
api.interceptors.response.use(
  (r) => {
    session.busy--
    return r.data
  },
  (error) => {
    session.busy--
    if (error.response?.status === 401 && sessionStorage.token) clear()
    const data = error.response?.data
    const message =
      data && typeof data === 'object'
        ? Object.entries(data)
            .map(
              ([field, value]) =>
                (['detail', 'non_field_errors', '0'].includes(field)
                  ? ''
                  : field + ' · ') + value,
            )
            .join(' ')
        : 'Нет ответа от API. Проверьте запуск ЛР3.'
    return Promise.reject(new Error(message))
  },
)
export async function restore() {
  if (sessionStorage.token)
    try {
      session.user = await api.get('users/me/')
    } catch (e) {
      clear()
      session.message = e.message
    }
}
export async function list(path) {
  const rows = []
  let page = 1
  while (true) {
    const result = await api.get(path, { params: { page } })
    if (Array.isArray(result)) return result
    rows.push(...result.results)
    if (!result.next) return rows
    page++
  }
}
