import axios from 'axios'

/**
 * Общий экземпляр axios для запросов к серверной части (ЛР3).
 * Адрес сервера задаётся в .env: VITE_API_URL=http://127.0.0.1:8000
 */
export const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
export const TOKEN_KEY = 'library_auth_token'

const http = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
})

// Перед каждым запросом добавляем токен Djoser: Authorization: Token <token>
http.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

// Если токен недействителен (401) — сбрасываем его и отправляем на страницу входа
let onUnauthorized = null
export function setUnauthorizedHandler(handler) {
  onUnauthorized = handler
}

http.interceptors.response.use(
  (response) => response,
  (error) => {
    const url = error.config?.url || ''
    if (error.response?.status === 401 && !url.includes('/auth/token/login/') && onUnauthorized) {
      onUnauthorized()
    }
    return Promise.reject(error)
  },
)

export default http
