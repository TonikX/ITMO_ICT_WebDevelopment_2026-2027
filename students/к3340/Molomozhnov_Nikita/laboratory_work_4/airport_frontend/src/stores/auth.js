import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import http from '@/api/http'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(null)

  const isAuthenticated = computed(() => !!token.value)

  async function login(username, password) {
    const { data } = await http.post('/auth/token/login/', { username, password })
    token.value = data.auth_token
    localStorage.setItem('token', data.auth_token)
    await fetchMe()
  }

  async function register(payload) {
    await http.post('/auth/users/', payload)
  }

  async function fetchMe() {
    const { data } = await http.get('/auth/users/me/')
    user.value = data
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
  }

  return { token, user, isAuthenticated, login, register, fetchMe, logout }
})