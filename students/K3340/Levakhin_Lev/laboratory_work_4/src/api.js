import { ref } from 'vue'

const base = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/').replace(/\/?$/, '/')
const tokenKey = 'north-zoo-token'
export const token = ref(sessionStorage.getItem(tokenKey))

export function setToken(value) {
  token.value = value
  if (value) sessionStorage.setItem(tokenKey, value)
  else sessionStorage.removeItem(tokenKey)
}

export async function api(path, { method = 'GET', body, authenticated = true } = {}) {
  const requestToken = authenticated ? token.value : null
  const headers = { Accept: 'application/json' }
  if (requestToken) headers.Authorization = 'Token ' + requestToken
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  let response
  try {
    response = await fetch(base + path, {
      method, headers, body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(15000),
    })
  } catch {
    throw new Error('Сервер не ответил. Проверьте подключение и повторите попытку.')
  }
  if (response.status === 401 && requestToken && requestToken === token.value) setToken(null)
  const data = response.status === 204 ? null : await response.json().catch(() => null)
  if (response.ok && (data !== null || response.status === 204)) return data

  const messages = Array.isArray(data) ? data : Object.values(data ?? {}).flat()
  throw new Error(messages.filter(value => typeof value === 'string').join(' · ')
    || `Сервер вернул неожиданный ответ (HTTP ${response.status}).`)
}
