import { reactive } from 'vue'

import api from './api'

export const auth = reactive({
  token: localStorage.getItem('token') || '',
  user: null,
})

export function setToken(token) {
  auth.token = token
  if (token) {
    localStorage.setItem('token', token)
  } else {
    localStorage.removeItem('token')
  }
}

export async function fetchMe() {
  if (!auth.token) return null
  try {
    const { data } = await api.get('/auth/users/me/')
    auth.user = data
    return data
  } catch (error) {
    if (error.response?.status === 401) setToken('')
    auth.user = null
    return null
  }
}

export async function login(username, password) {
  const { data } = await api.post('/auth/token/login/', { username, password })
  setToken(data.auth_token)
  await fetchMe()
}

export async function logout() {
  try {
    if (auth.token) await api.post('/auth/token/logout/')
  } catch (error) {
    // Токен уже мог быть удалён на сервере — локальный выход всё равно нужен.
  }
  setToken('')
  auth.user = null
}
