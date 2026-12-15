import { computed, reactive } from 'vue'
import { http, setUnauthorizedHandler, TOKEN_KEY } from '@/api/http'
import router from '@/router'

// Простое реактивное хранилище вместо Pinia: токен и текущий пользователь.
const state = reactive({
  token: localStorage.getItem(TOKEN_KEY),
  user: null,
})

function saveToken(token) {
  state.token = token
  if (token) {
    localStorage.setItem(TOKEN_KEY, token)
  } else {
    localStorage.removeItem(TOKEN_KEY)
  }
}

async function loadMe() {
  const { data } = await http.get('/auth/users/me/')
  state.user = data
  return data
}

async function login(username, password) {
  const { data } = await http.post('/auth/token/login/', { username, password })
  saveToken(data.auth_token)
  await loadMe()
}

async function register(payload) {
  await http.post('/auth/users/', payload)
}

async function logout() {
  try {
    if (state.token) await http.post('/auth/token/logout/')
  } catch {
    // Токен уже недействителен — достаточно удалить его локально.
  }
  clearSession()
}

function clearSession() {
  saveToken(null)
  state.user = null
}

setUnauthorizedHandler(() => {
  if (!state.token) return
  clearSession()
  router.push({ name: 'login', query: { expired: '1' } })
})

export const auth = {
  state,
  isAuthenticated: computed(() => Boolean(state.token)),
  isDirector: computed(() => state.user?.role === 'director'),
  loadMe,
  login,
  register,
  logout,
  clearSession,
}
