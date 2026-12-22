const origin = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8003'

const labels = {
  username: 'Имя пользователя',
  email: 'Электронная почта',
  password: 'Пароль',
  new_username: 'Новое имя пользователя',
  current_password: 'Текущий пароль',
  new_password: 'Новый пароль',
}

class ApiError extends Error {
  constructor(status, data) {
    const message = Object.entries(data).map(([field, value]) => {
      const detail = Array.isArray(value) ? value.join(' ') : value
      return labels[field] ? `${labels[field]} — ${detail}` : detail
    }).join(' ')
    super(message || `Сервер ответил с ошибкой ${status}.`)
    this.status = status
  }
}

export async function request(path, { method = 'GET', body, token, csv = false } = {}) {
  const headers = { Accept: csv ? '*/*' : 'application/json' }
  if (token) headers.Authorization = `Token ${token}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'

  let response
  try {
    response = await fetch(new URL(path, origin), {
      method,
      headers,
      body: JSON.stringify(body),
    })
  } catch {
    throw new Error('Нет соединения с API. Проверьте, запущена ли ЛР3.')
  }

  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    throw new ApiError(response.status, data)
  }
  if (csv) return response.blob()
  return response.status === 204 ? undefined : response.json()
}
