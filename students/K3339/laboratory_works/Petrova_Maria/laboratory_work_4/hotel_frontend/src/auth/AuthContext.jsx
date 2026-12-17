import { useEffect, useState } from 'react'
import { AuthContext } from './context.js'
import api, { getErrorMessage, TOKEN_KEY } from '../services/api.js'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(() => Boolean(sessionStorage.getItem(TOKEN_KEY)))
  const [error, setError] = useState('')

  function clearAuth() {
    sessionStorage.removeItem(TOKEN_KEY)
    setUser(null)
    setError('')
  }

  async function refreshUser() {
    const token = sessionStorage.getItem(TOKEN_KEY)
    const response = await api.get('/auth/current-user/')
    // Ответ старого запроса не должен восстанавливать уже завершённую сессию.
    if (token && sessionStorage.getItem(TOKEN_KEY) === token) setUser(response.data)
    return response.data
  }

  async function checkAuth() {
    setLoading(true)
    setError('')
    try {
      if (sessionStorage.getItem(TOKEN_KEY)) await refreshUser()
      else setUser(null)
    } catch (error) {
      setUser(null)
      if (sessionStorage.getItem(TOKEN_KEY)) setError(getErrorMessage(error))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let active = true
    const controller = new AbortController()
    window.addEventListener('hotel-auth-expired', clearAuth)
    const token = sessionStorage.getItem(TOKEN_KEY)
    if (token) {
      api.get('/auth/current-user/', { signal: controller.signal })
        .then(response => { if (active && sessionStorage.getItem(TOKEN_KEY) === token) setUser(response.data) })
        .catch(error => {
          if (active && sessionStorage.getItem(TOKEN_KEY)) setError(getErrorMessage(error))
        })
        .finally(() => { if (active) setLoading(false) })
    }
    return () => {
      active = false
      controller.abort()
      window.removeEventListener('hotel-auth-expired', clearAuth)
    }
  }, [])

  async function login(username, password) {
    const response = await api.post('/auth/token/login/', { username, password }, { publicRequest: true })
    sessionStorage.setItem(TOKEN_KEY, response.data.auth_token)
    try {
      await refreshUser()
      setError('')
    } catch (error) {
      if (sessionStorage.getItem(TOKEN_KEY)) setError(getErrorMessage(error))
      throw error
    }
  }

  async function logout() {
    await api.post('/auth/token/logout/')
    clearAuth()
  }

  return <AuthContext.Provider value={{ user, loading, error, login, logout, refreshUser, checkAuth }}>{children}</AuthContext.Provider>
}

