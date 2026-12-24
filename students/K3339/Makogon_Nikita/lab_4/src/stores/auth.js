import { ref, computed } from 'vue'
import api, { getToken, setToken, clearToken } from '../api/client'

const token = ref(getToken())
const user = ref(null)

export function useAuth() {
  const isAuthenticated = computed(() => Boolean(token.value))

  async function fetchMe() {
    if (!token.value) {
      user.value = null
      return null
    }
    const { data } = await api.get('/auth/users/me/')
    user.value = data
    return data
  }

  async function login(username, password) {
    const { data } = await api.post('/auth/token/login/', { username, password })
    setToken(data.auth_token)
    token.value = data.auth_token
    await fetchMe()
  }

  async function register({ username, email, password }) {
    await api.post('/auth/users/', { username, email, password })
  }

  async function logout() {
    try {
      if (token.value) {
        await api.post('/auth/token/logout/')
      }
    } catch {
      // Если токен уже отозван, всё равно очищаем локальную сессию
    } finally {
      clearToken()
      token.value = null
      user.value = null
    }
  }

  function resetLocalAuth() {
    clearToken()
    token.value = null
    user.value = null
  }

  return {
    token,
    user,
    isAuthenticated,
    fetchMe,
    login,
    register,
    logout,
    resetLocalAuth,
  }
}