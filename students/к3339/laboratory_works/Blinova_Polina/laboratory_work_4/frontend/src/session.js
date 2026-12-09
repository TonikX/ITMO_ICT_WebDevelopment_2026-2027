import { reactive } from 'vue'
import { configureSession, get, save } from './api.js'

export const session = reactive({ authenticated: false, profile: null, notice: '' })
let onExpire = () => {}
export function setExpireHandler(handler) { onExpire = handler }

export function clearSession() {
  configureSession('')
  session.authenticated = false
  session.profile = null
}

export async function login(username, password) {
  const { auth_token: token } = await save('post', 'auth/token/login/', { username, password }, { anonymous: true })
  if (!token) throw new Error('В ответе сервера отсутствует токен.')
  configureSession(token, () => {
    clearSession()
    session.notice = 'Сеанс завершён. Войдите снова.'
    onExpire()
  })
  session.authenticated = true
}

export async function loadProfile() {
  session.profile = await get('auth/users/me/')
}

export async function logout() {
  try {
    await save('post', 'auth/token/logout/')
  } finally {
    clearSession()
  }
}
