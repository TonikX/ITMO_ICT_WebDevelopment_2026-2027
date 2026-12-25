import { reactive, ref } from 'vue'

const base = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8300'
export const user = ref(null)
export const db = reactive({})
export const termId = ref(null)
export const token = ref(sessionStorage.getItem('token'))

export function setToken(value) {
  token.value = value
  if (value) sessionStorage.setItem('token', value)
  else {
    sessionStorage.removeItem('token')
    user.value = null
    termId.value = null
    for (const key of Object.keys(db)) delete db[key]
  }
}

export async function api(path, method = 'GET', data) {
  const headers = { Accept: path.endsWith('/report/') ? 'text/html' : 'application/json' }
  if (token.value) headers.Authorization = 'Token ' + token.value
  if (data) headers['Content-Type'] = 'application/json'
  let response
  try {
    response = await fetch(base + path, { method, headers, body: JSON.stringify(data) })
  } catch {
    throw Error('Нет соединения с сервером. Проверьте, запущен ли Django.')
  }
  if (response.status === 204) return
  const body = response.headers.get('content-type')?.includes('application/json')
    ? await response.json()
    : await response.text()
  if (!response.ok) {
    if (response.status === 401 && headers.Authorization === 'Token ' + token.value) setToken(null)
    const message =
      typeof body === 'object'
        ? Object.values(body).flat().join(' ')
        : 'Ошибка сервера ' + response.status
    throw Error(message)
  }
  return body
}

export async function load(...keys) {
  const current = token.value
  const rows = await Promise.all(keys.map(key => api('/' + key + '/')))
  if (current !== token.value) return
  keys.forEach((key, i) => db[key] = rows[i])
  if (db.terms && !db.terms.some(t => t.id === termId.value)) termId.value = db.terms[0]?.id
}
