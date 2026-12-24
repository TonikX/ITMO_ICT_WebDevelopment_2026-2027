const base = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8001'
const labels = {
  username: 'Логин',
  password: 'Пароль',
  email: 'Почта',
  room: 'Номер',
  guest: 'Постоялец',
  check_in: 'Заезд',
  check_out: 'Выезд',
  floor: 'Этаж',
  employee: 'Сотрудник',
  weekday: 'День',
  passport_number: 'Паспорт',
  number: 'Номер',
  daily_rate: 'Тариф',
  phone: 'Телефон',
  end: 'Конец периода',
}
export async function api(path, method = 'GET', data) {
  const headers = { Accept: 'application/json' }
  if (sessionStorage.token) headers.Authorization = 'Token ' + sessionStorage.token
  if (data) headers['Content-Type'] = 'application/json'
  const response = await fetch(base + path, { method, headers, body: JSON.stringify(data) }).catch(
    () => {
      throw Error('Сервер недоступен. Проверьте запуск Django и подключение к API.')
    },
  )
  if (response.status === 204) return
  const body = await response.json().catch(() => null)
  if (response.status === 401 && sessionStorage.token) {
    sessionStorage.removeItem('token')
    window.dispatchEvent(new Event('session-end'))
    throw Error('Войдите в систему ещё раз.')
  }
  if (!response.ok) {
    if (path === '/auth/token/login/') throw Error('Проверьте логин и пароль.')
    if (path.startsWith('/api/shifts/') && body?.non_field_errors)
      throw Error('У сотрудника уже есть смена в этот день.')
    const message = Object.entries(body || {})
      .map(([k, v]) => (labels[k] ? labels[k] + ' — ' : '') + [v].flat().join(' '))
      .join(' ')
    throw Error(message || 'Ошибка сервера ' + response.status)
  }
  return body
}

export async function collection(name) {
  const rows = []
  let page = 1,
    result
  do {
    result = await api('/api/' + name + '/?page=' + page++)
    rows.push(...result.results)
  } while (result.next)
  return rows
}

export const price = (value) =>
  Number(value).toLocaleString('ru-RU', { maximumFractionDigits: 2 }) + ' ₽'
export const fmt = (date) => (date ? date.split('-').reverse().join('.') : '—')
export const days = [
  'Понедельник',
  'Вторник',
  'Среда',
  'Четверг',
  'Пятница',
  'Суббота',
  'Воскресенье',
]
export const options = (names) => names.map((title, i) => ({ title, value: i + 1 }))
