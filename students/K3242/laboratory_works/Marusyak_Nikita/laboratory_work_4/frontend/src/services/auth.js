import { ref } from 'vue'
import api from './api'

export const authToken = ref(localStorage.getItem('auth_token'))

export async function login(username, password) {
  const response = await api.post('/auth/token/login/', {
    username,
    password,
  })

  authToken.value = response.data.auth_token
  localStorage.setItem('auth_token', authToken.value)
}

export async function logout() {
  await api.post('/auth/token/logout/')
  localStorage.removeItem('auth_token')
  authToken.value = null
}
