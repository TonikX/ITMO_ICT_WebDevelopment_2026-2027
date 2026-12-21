import { ref, reactive } from 'vue'

const base = import.meta.env.VITE_API_URL || 'http://127.0.0.1:9030/api/'
export const token = ref(localStorage.getItem('token'))
export const user = ref(null)
export const data = reactive({
  offices: [], brokers: [], manufacturers: [], products: [],
  'trade-sessions': [], lots: [],
})

export function signOut() {
  localStorage.removeItem('token')
  token.value = null
  user.value = null
  for (const key of Object.keys(data)) data[key] = []
}

const labels = {
  username: 'Логин', password: 'Пароль', email: 'Почта',
  current_password: 'Текущий пароль', new_password: 'Новый пароль',
  product_code: 'Код товара', lot_number: 'Номер партии', items: 'Состав партии',
  quantity: 'Количество', unit_price: 'Цена', contract_signed_on: 'Дата договора',
  shipped_on: 'Дата отгрузки', monthly_office_fee: 'Взнос',
}

function errorText(value) {
  if (Array.isArray(value)) return value.map(errorText).join(' ')
  if (value && typeof value === 'object') {
    return Object.entries(value).map(([key, message]) =>
      (labels[key] ? labels[key] + ': ' : '') + errorText(message)
    ).join(' ')
  }
  return value
}

export async function api(path, method = 'GET', body) {
  const headers = {}
  const currentToken = token.value
  if (currentToken) headers.Authorization = 'Token ' + currentToken
  if (body) headers['Content-Type'] = 'application/json'
  let response
  try {
    response = await fetch(base + path, { method, headers, body: JSON.stringify(body) })
  } catch {
    throw new Error('Нет связи с сервером. Проверьте подключение и повторите запрос.')
  }
  if (response.status === 401 && currentToken === token.value && currentToken) signOut()
  if (response.status === 204) return
  const result = await response.json().catch(() => null)
  if (!response.ok) {
    if (result?.lot_number?.[0]?.includes('уже существует')) {
      throw new Error('Партия с таким номером уже существует.')
    }
    if (result?.product_code?.[0]?.includes('уже существует')) {
      throw new Error('Товар с таким кодом уже существует.')
    }
    throw new Error(errorText(result) || 'Ошибка сервера ' + response.status)
  }
  return result
}

export async function loadData() {
  const currentToken = token.value
  const keys = Object.keys(data)
  const rows = await Promise.all(keys.map(key => api(key + '/')))
  if (currentToken === token.value) keys.forEach((key, i) => { data[key] = rows[i] })
}

export const byId = (key, id) => data[key].find(row => row.id === id)

export function date(value) {
  return value ? value.split('-').reverse().join('.') : '—'
}

export function sessionDate(value) {
  return new Date(value).toLocaleString('ru-RU', {
    day: '2-digit', month: 'long', year: 'numeric',
    hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Moscow',
  })
}

export function money(value) {
  return Number(value).toLocaleString('ru-RU', { style: 'currency', currency: 'RUB' })
}
