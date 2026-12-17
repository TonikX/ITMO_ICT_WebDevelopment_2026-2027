import axios from 'axios'
import type { AxiosError } from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  headers: { 'Content-Type': 'application/json' },
  timeout: 15000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('zoo_auth_token')
  if (token) {
    config.headers.set('Authorization', `Token ${token}`)
  }
  return config
})

function collectErrorMessages(value: unknown, prefix = ''): string[] {
  if (typeof value === 'string') return [prefix ? `${prefix}: ${value}` : value]
  if (Array.isArray(value)) return value.flatMap((item) => collectErrorMessages(item, prefix))
  if (value && typeof value === 'object') {
    return Object.entries(value as Record<string, unknown>).flatMap(([key, nested]) =>
      collectErrorMessages(nested, prefix ? `${prefix}.${key}` : key),
    )
  }
  return []
}

export function getApiError(error: unknown): string {
  if (!axios.isAxiosError(error)) {
    return error instanceof Error ? error.message : 'Произошла неизвестная ошибка.'
  }

  const axiosError = error as AxiosError<unknown>
  const messages = collectErrorMessages(axiosError.response?.data)
  if (messages.length) return messages.join('\n')

  if (axiosError.code === 'ECONNABORTED') return 'Превышено время ожидания ответа сервера.'
  if (!axiosError.response) return 'Не удалось подключиться к серверу. Проверьте, запущен ли Django.'
  if (axiosError.response.status === 401) return 'Сессия недействительна или истекла. Войдите в систему повторно.'
  if (axiosError.response.status === 403) return 'Недостаточно прав. Проверьте членство пользователя в группе Staff или Admin.'
  return `Ошибка сервера: HTTP ${axiosError.response.status}.`
}

export default api
