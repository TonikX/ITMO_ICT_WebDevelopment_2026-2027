import { setToken, token } from './session'

const apiOrigin = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8004').replace(/\/+$/, '')

export async function request(path, { method = 'GET', body, query, publicRequest = false, acceptPdf = false } = {}) {
  const url = new URL(path, apiOrigin)
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== '' && value != null) url.searchParams.set(key, value)
  }

  const requestToken = publicRequest ? null : token.value
  const headers = { Accept: acceptPdf ? 'application/pdf, application/json' : 'application/json' }
  if (requestToken) headers.Authorization = `Token ${requestToken}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'

  let response
  try {
    response = await fetch(url, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new Error('Не удалось подключиться к серверу. Проверьте, запущен ли школьный API.')
  }

  if (response.status === 401 && requestToken && token.value === requestToken) {
    setToken(null)
  }
  if (!response.ok) {
    const error = new Error(`Сервер вернул ошибку HTTP ${response.status}.`)
    error.status = response.status
    error.fields = await response.json().catch(() => null)
    throw error
  }
  if (response.status === 204) return null
  return acceptPdf ? response.blob() : response.json()
}

const authLabels = {
  username: 'Логин',
  email: 'Электронная почта',
  password: 'Пароль',
  re_password: 'Повтор пароля',
  current_password: 'Текущий пароль',
  new_password: 'Новый пароль',
  new_username: 'Новый логин',
}

export function errorText(error, labels = {}) {
  if (error.status === 404) return 'Запись не найдена. Обновите страницу и повторите выбор.'
  if (error.status === 401 && !error.fields) return 'Войдите в систему ещё раз.'
  if (error.status >= 500) return 'Сервер не смог обработать запрос. Повторите попытку позже.'
  if (!error.fields) return error.message
  if (Array.isArray(error.fields)) return error.fields.join('\n')
  return Object.entries(error.fields).map(([field, messages]) => {
    const label = labels[field] ?? authLabels[field]
    const message = (Array.isArray(messages) ? messages : [messages]).join(' ')
    return label ? `${label}: ${message}` : message
  }).join('\n') || error.message
}
