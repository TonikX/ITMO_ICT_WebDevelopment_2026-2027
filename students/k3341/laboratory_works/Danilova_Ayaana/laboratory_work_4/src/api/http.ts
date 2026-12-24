import axios from 'axios'
import type { ApiError } from '@/types/api'

export const AUTH_TOKEN_KEY = 'auth_token'
const PUBLIC_ENDPOINTS = new Set(['/auth/users/', '/auth/token/login/'])
let onUnauthorized: () => void = () => {}

export function setUnauthorizedHandler(handler: () => void): void {
  onUnauthorized = handler
}

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL?.trim() || 'http://127.0.0.1:8000/api',
  timeout: 15000,
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem(AUTH_TOKEN_KEY)
  if (token && !PUBLIC_ENDPOINTS.has(config.url ?? '')) {
    config.headers.set('Authorization', 'Token ' + token)
  }
  return config
})

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function collectErrors(value: unknown, path: string, fields: Record<string, string[]>): void {
  if (typeof value === 'string') {
    const messages = (fields[path] ??= [])
    messages.push(value)
  } else if (Array.isArray(value)) {
    value.forEach((entry: unknown, index) => {
      collectErrors(
        entry,
        typeof entry === 'string' ? path : [path, index].filter(String).join('.'),
        fields,
      )
    })
  } else if (isRecord(value)) {
    for (const [key, entry] of Object.entries(value)) {
      collectErrors(entry, [path, key].filter(Boolean).join('.'), fields)
    }
  }
}

export function asApiError(error: unknown): ApiError {
  if (isRecord(error) && typeof error.message === 'string' && isRecord(error.fields)) {
    const fields: Record<string, string[]> = Object.create(null)
    for (const [key, value] of Object.entries(error.fields)) {
      if (Array.isArray(value)) {
        fields[key] = value.filter((item: unknown): item is string => typeof item === 'string')
      }
    }
    return {
      status: typeof error.status === 'number' ? error.status : undefined,
      message: error.message,
      fields,
    }
  }
  if (!axios.isAxiosError<unknown>(error)) {
    return { message: 'Не удалось выполнить запрос.', fields: {} }
  }

  const status = error.response?.status
  const fields: Record<string, string[]> = Object.create(null)
  const data = error.response?.data
  if (isRecord(data) || Array.isArray(data)) collectErrors(data, '', fields)
  const general = [fields.detail, fields.non_field_errors, fields['']].flatMap(
    (messages) => messages ?? [],
  )
  delete fields.detail
  delete fields.non_field_errors
  delete fields['']
  const message =
    general.join(' ') ||
    (status === 400
      ? Object.keys(fields).length
        ? ''
        : 'Проверьте данные запроса.'
      : status === 403
        ? 'У вас нет прав на это действие.'
        : status === 401
          ? 'Войдите в систему.'
          : status
            ? 'Сервер вернул ошибку (' + status + ').'
            : error.code === 'ECONNABORTED'
              ? 'Сервер не ответил вовремя.'
              : 'Не удалось подключиться к серверу.')
  return { status, message, fields }
}

http.interceptors.response.use(undefined, (error: unknown) => {
  if (
    axios.isAxiosError(error) &&
    error.response?.status === 401 &&
    !PUBLIC_ENDPOINTS.has(error.config?.url ?? '') &&
    error.config?.headers.get('Authorization') === 'Token ' + localStorage.getItem(AUTH_TOKEN_KEY)
  ) {
    localStorage.removeItem(AUTH_TOKEN_KEY)
    onUnauthorized()
  }
  return Promise.reject(asApiError(error))
})
