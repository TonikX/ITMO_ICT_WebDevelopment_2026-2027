import axios from 'axios'
import { reactive } from 'vue'

const tokenKey = 'prel-lr4-token'
export const session = reactive({ user: null })
export const api = axios.create({ baseURL: 'http://127.0.0.1:9030/api/', timeout: 10000 })

export function clearSession() {
  sessionStorage.removeItem(tokenKey)
  delete api.defaults.headers.common.Authorization
  session.user = null
}

function setToken(token) {
  sessionStorage.setItem(tokenKey, token)
  api.defaults.headers.common.Authorization = 'Token ' + token
}

export async function loadUser() {
  const { data } = await api.get('auth/users/me/')
  session.user = data
}

export async function restoreSession() {
  const token = sessionStorage.getItem(tokenKey)
  if (token) {
    setToken(token)
    await loadUser()
  }
}

export async function signIn(credentials) {
  const { data } = await api.post('auth/token/login/', credentials)
  setToken(data.auth_token)
  await loadUser()
}

api.interceptors.response.use(response => response, error => {
  if (error.response?.status === 401) clearSession()
  return Promise.reject(error)
})

export function errorMessage(error) {
  const body = error.response?.data
  if (Array.isArray(body)) return body.join(' · ')
  if (body && typeof body === 'object') {
    return Object.entries(body).map(([key, value]) =>
      ['detail', 'non_field_errors'].includes(key) ? String(value) : key + ' — ' + String(value)
    ).join(' · ')
  }
  return 'Не удалось связаться с API. Проверь запуск ЛР3.'
}
