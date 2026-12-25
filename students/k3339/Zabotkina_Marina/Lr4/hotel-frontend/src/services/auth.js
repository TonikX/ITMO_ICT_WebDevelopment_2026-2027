import { reactive } from 'vue'
import api from './api'

export const authState = reactive({
  token: localStorage.getItem('auth_token') || null,
  user: null,
  get isAuthenticated() {
    return Boolean(this.token)
  },
})

export function setToken(token) {
  authState.token = token
  if (token) {
    localStorage.setItem('auth_token', token)
  } else {
    localStorage.removeItem('auth_token')
    authState.user = null
  }
}

export async function loginUser(username, password) {
  const response = await api.post('/auth/token/login/', { username, password })
  setToken(response.data.auth_token)
  await fetchCurrentUser()
  return response.data
}

export async function registerUser({ username, email, password }) {
  const response = await api.post('/auth/users/', { username, email, password })
  return response.data
}

export async function fetchCurrentUser() {
  if (!authState.token) return null
  const response = await api.get('/auth/users/me/')
  authState.user = response.data
  return response.data
}

export async function logoutUser() {
  try {
    if (authState.token) {
      await api.post('/auth/token/logout/')
    }
  } finally {
    setToken(null)
  }
}