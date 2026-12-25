import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env?.VITE_API_URL || 'http://127.0.0.1:8004',
  timeout: 10000,
  headers: { Accept: 'application/json' },
})

export function errorText(error) {
  const data = error.response?.data
  if (!data) return 'Не удалось связаться с сервером. Проверьте запуск Django и CORS.'
  if (typeof data === 'string') return data
  if (typeof data.detail === 'string') return data.detail
  return Object.entries(data).map(([field, messages]) =>
    `${field}: ${Array.isArray(messages) ? messages.join(', ') : JSON.stringify(messages)}`
  ).join(' · ') || `Ошибка ${error.response.status}`
}

export async function list(resource) {
  const response = await api.get(`/api/${resource}/`)
  return response.data
}
