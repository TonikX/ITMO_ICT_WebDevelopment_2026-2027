import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8001',
  timeout: 10000,
})

export function errorText(error) {
  if (!error.response) return 'Не удалось связаться с warriors_project на порту 8001'
  return JSON.stringify(error.response.data)
}
