import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  const isPublicAuth =
    config.url === '/auth/token/login/' ||
    (config.url === '/auth/users/' && config.method === 'post')

  if (token && !isPublicAuth) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

export function formatApiError(error) {
  const data = error?.response?.data
  if (!data) return 'Ошибка соединения с сервером'
  if (typeof data === 'string') return data
  if (data.detail) return data.detail
  if (data.error) return data.error

  return Object.entries(data)
    .map(([field, messages]) => {
      const text = Array.isArray(messages) ? messages.join(', ') : String(messages)
      return field === 'non_field_errors' ? text : `${field}: ${text}`
    })
    .join(' | ')
}

export default api