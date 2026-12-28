import { ref } from 'vue'

export const user = ref(null)
export const error = ref('')
export const busy = ref(false)

export async function run(action) {
  error.value = ''
  busy.value = true
  try {
    await action()
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}

export async function api(path, method = 'GET', body) {
  const headers = {}
  if (sessionStorage.token) headers.Authorization = 'Token ' + sessionStorage.token
  if (body) headers['Content-Type'] = 'application/json'
  const response = await fetch('http://127.0.0.1:8000/' + path, {
    method, headers, body: JSON.stringify(body)
  }).catch(() => { throw Error('Нет связи с сервером. Проверьте запуск Django.') })
  if (response.status === 204) return
  const data = await response.json().catch(() => null)
  if (response.status === 401) clearSession()
  if (!response.ok) throw Error(data ? Object.values(data).flat().join(' ') : 'Ошибка сервера')
  return data
}

export function clearSession() {
  sessionStorage.removeItem('token')
  user.value = null
}

export async function list(kind) {
  const rows = []
  let page = 1
  while (true) {
    const data = await api('api/' + kind + '/?page=' + page++)
    rows.push(...data.results)
    if (!data.next) return rows
  }
}
