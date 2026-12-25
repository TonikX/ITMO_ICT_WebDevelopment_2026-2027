import { reactive } from 'vue'
import { api } from './api.js'

const storage = typeof sessionStorage === 'undefined' ? null : sessionStorage
const tokenKey = 'gameshelf_token'
export const auth = reactive({ token: storage?.getItem(tokenKey) || '', user: null, ready: false })

function saveToken(token) {
  auth.token = token
  if (token) storage?.setItem(tokenKey, token)
  else storage?.removeItem(tokenKey)
}

export function clearAuth() {
  saveToken('')
  auth.user = null
}

api.interceptors.request.use(config => {
  if (auth.token) config.headers.Authorization = `Token ${auth.token}`
  return config
})

api.interceptors.response.use(undefined, error => {
  if (error.response?.status === 401 &&
      error.config?.headers?.Authorization === `Token ${auth.token}`) clearAuth()
  return Promise.reject(error)
})

export async function refreshUser() {
  const { data } = await api.get('/auth/users/me/')
  auth.user = data
  return data
}

let restoring
export async function restoreAuth() {
  if (!restoring) restoring = (async () => {
    try {
      if (auth.token) await refreshUser()
    } catch (error) {
      // При недоступном сервере токен остаётся в sessionStorage до следующего открытия.
      if (error.response?.status === 401) clearAuth()
    } finally { auth.ready = true }
  })()
  return restoring
}

export async function login(username, password) {
  const { data } = await api.post('/auth/token/login/', { username, password })
  saveToken(data.auth_token)
  try {
    await refreshUser()
  } catch (error) {
    clearAuth()
    throw error
  }
}

export async function logout() {
  if (auth.token) await api.post('/auth/token/logout/')
  clearAuth()
}
