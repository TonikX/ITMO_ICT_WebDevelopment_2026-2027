import { shallowRef } from 'vue'
import { api, getToken, setToken } from './api'

export const currentUser = shallowRef(null)

async function fetchUser() {
  currentUser.value = await api('/auth/users/me/')
}

export async function restoreSession() {
  if (!getToken() || currentUser.value) return
  try {
    await fetchUser()
  } catch (error) {
    if (error.status === 401 || error.status === 403) setToken(null)
    throw error
  }
}

export async function signIn(credentials) {
  const result = await api('/auth/token/login/', { method: 'POST', data: credentials })
  setToken(result.auth_token)
  try {
    await fetchUser()
  } catch (error) {
    setToken(null)
    throw error
  }
}

export async function updateProfile(data) {
  currentUser.value = await api('/auth/users/me/', { method: 'PATCH', data })
}

export async function signOut() {
  await api('/auth/token/logout/', { method: 'POST' })
  setToken(null)
  currentUser.value = null
}
