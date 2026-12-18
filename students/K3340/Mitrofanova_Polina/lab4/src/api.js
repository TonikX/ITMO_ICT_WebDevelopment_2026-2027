import { ref } from 'vue'

const base = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/'
export const token = ref(sessionStorage.getItem('token'))
export function session(value) {
  token.value = value
  if (value) sessionStorage.setItem('token', value)
  else sessionStorage.removeItem('token')
}

export async function api(path, method = 'GET', data) {
  const headers = {}
  if (token.value) headers.Authorization = 'Token ' + token.value
  if (data) headers['Content-Type'] = 'application/json'
  const response = await fetch(base + path, { method, headers, body: JSON.stringify(data) })
  if (response.status === 401 && token.value) session(null)
  if (response.status === 204) return
  const result = await response.json().catch(() => null)
  if (!response.ok || !result) {
    throw new Error(result ? Object.entries(result).map(([key,value]) =>
      ['detail','error','non_field_errors'].includes(key) ? value : key + ' — ' + value
    ).join(' · ') : 'Ошибка сервера ' + response.status)
  }
  return result
}
