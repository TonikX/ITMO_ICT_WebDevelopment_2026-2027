import axios from 'axios'

const TOKEN_KEY = 'hotel_auth_token'

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

export function setUnauthorizedHandler(handler) {
  api.interceptors.response.use(
    (response) => response,
    (error) => {
      const url = error.config?.url || ''
      const isLoginRequest = url.includes('/auth/token/login/')
      if (error.response?.status === 401 && !isLoginRequest) {
        clearToken()
        handler()
      }
      return Promise.reject(error)
    }
  )
}

export function extractApiError(error, fallback = 'Произошла ошибка при обращении к серверу.') {
  if (!error.response) {
    return 'Не удалось подключиться к серверу. Проверьте, запущен ли Django.'
  }
  const data = error.response.data
  if (!data) {
    return `${fallback} (код ${error.response.status})`
  }
  if (typeof data === 'string') {
    return data.length < 300 ? data : `${fallback} (код ${error.response.status})`
  }
  if (Array.isArray(data)) {
    return data.join(' ')
  }
  if (typeof data === 'object') {
    const messages = []
    for (const [key, value] of Object.entries(data)) {
      const text = Array.isArray(value) ? value.join(' ') : String(value)
      if (key === 'detail' || key === 'non_field_errors') {
        messages.push(text)
      } else {
        messages.push(`${key}: ${text}`)
      }
    }
    if (messages.length > 0) {
      return messages.join(' | ')
    }
  }
  return fallback
}

export default api