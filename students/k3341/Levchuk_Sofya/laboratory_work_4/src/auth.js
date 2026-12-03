import { reactive } from 'vue'
import { http } from './api'

export const auth = reactive({ user: null })

export async function loadUser() {
  const { data } = await http.get('/auth/users/me/')
  auth.user = data
}

export async function login(values) {
  const { data } = await http.post('/auth/token/login/', values)
  sessionStorage.setItem('insurance_token', data.auth_token)
  await loadUser()
}

export function clearAuth() {
  sessionStorage.removeItem('insurance_token')
  auth.user = null
}

export async function logout() {
  await http.post('/auth/token/logout/')
  clearAuth()
}
