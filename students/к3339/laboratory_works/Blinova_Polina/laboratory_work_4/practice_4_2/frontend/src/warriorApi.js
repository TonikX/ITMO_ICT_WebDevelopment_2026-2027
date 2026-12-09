import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_PRACTICE_API || 'http://localhost:8000',
  timeout: 8000,
})

export function errorMessage(error) {
  return error.response
    ? 'Ошибка ' + error.response.status + ': ' + JSON.stringify(error.response.data)
    : 'Сервер недоступен. Проверьте запуск backend и разрешённый origin.'
}
