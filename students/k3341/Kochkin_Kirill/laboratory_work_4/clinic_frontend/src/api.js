const apiUrl = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
const tokenKey = 'clinic-token'

export function getToken() {
  return sessionStorage.getItem(tokenKey)
}

export function setToken(token) {
  if (token) {
    sessionStorage.setItem(tokenKey, token)
  } else {
    sessionStorage.removeItem(tokenKey)
  }
}

export async function api(path, { method = 'GET', data, signal } = {}) {
  const headers = { Accept: 'application/json' }
  const token = getToken()
  if (token) headers.Authorization = `Token ${token}`
  if (data !== undefined) headers['Content-Type'] = 'application/json'

  let response
  try {
    response = await fetch(apiUrl + path, {
      method,
      headers,
      signal,
      body: data === undefined ? undefined : JSON.stringify(data),
    })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new Error('Не удалось подключиться к серверу клиники.')
  }

  if (response.status === 204) return null
  const body = await response.json().catch(() => null)
  if (!response.ok) {
    const messages = body ? Object.values(body).flat().filter((message) => typeof message === 'string') : []
    const error = new Error(messages.join(' ') || 'Сервер не смог выполнить запрос.')
    error.status = response.status
    throw error
  }
  return body
}
