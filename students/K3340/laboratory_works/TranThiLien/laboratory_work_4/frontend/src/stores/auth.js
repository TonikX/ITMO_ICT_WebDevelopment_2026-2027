import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import http, { TOKEN_KEY } from '@/api/http'

/**
 * Авторизация через Djoser (серверная часть ЛР3):
 *   POST /auth/users/                 — регистрация
 *   POST /auth/token/login/           — получение токена
 *   POST /auth/token/logout/          — выход
 *   GET/PATCH /auth/users/me/         — текущий пользователь, изменение данных
 *   POST /auth/users/set_username/    — смена логина
 *   POST /auth/users/set_password/    — смена пароля
 */
export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem(TOKEN_KEY))
  const user = ref(null)

  const isAuthenticated = computed(() => !!token.value)
  const displayName = computed(() => {
    if (!user.value) return ''
    const full = [user.value.first_name, user.value.last_name].filter(Boolean).join(' ')
    return full || user.value.username
  })

  function setToken(value) {
    token.value = value
    if (value) localStorage.setItem(TOKEN_KEY, value)
    else localStorage.removeItem(TOKEN_KEY)
  }

  async function register({ username, email, password }) {
    await http.post('/auth/users/', { username, email, password })
    // сразу входим под новым пользователем
    await login({ username, password })
  }

  async function login({ username, password }) {
    const { data } = await http.post('/auth/token/login/', { username, password })
    setToken(data.auth_token)
    await fetchMe()
  }

  async function fetchMe() {
    const { data } = await http.get('/auth/users/me/')
    user.value = data
    return data
  }

  async function updateProfile(payload) {
    const { data } = await http.patch('/auth/users/me/', payload)
    user.value = data
    return data
  }

  async function setUsername({ current_password, new_username }) {
    await http.post('/auth/users/set_username/', { current_password, new_username })
    await fetchMe()
  }

  async function setPassword({ current_password, new_password }) {
    await http.post('/auth/users/set_password/', { current_password, new_password })
  }

  async function logout() {
    try {
      if (token.value) await http.post('/auth/token/logout/')
    } catch {
      // токен мог уже устареть — всё равно выходим локально
    }
    clear()
  }

  function clear() {
    setToken(null)
    user.value = null
  }

  return {
    token, user, isAuthenticated, displayName,
    register, login, fetchMe, updateProfile, setUsername, setPassword, logout, clear,
  }
})
