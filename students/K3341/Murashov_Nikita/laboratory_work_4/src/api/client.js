/**
 * Базовый HTTP-клиент (Axios) для взаимодействия с DRF-бэкендом.
 * Подставляет токен авторизации Djoser и нормализует ошибки API.
 */
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
})

// Автоматически добавляем заголовок Token-аутентификации, если пользователь вошёл в систему
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers = config.headers || {}
      config.headers.Authorization = `Token ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

const FIELD_LABELS = {
  username: 'Логин',
  password: 'Пароль',
  current_password: 'Текущий пароль',
  new_password: 'Новый пароль',
  re_new_password: 'Подтверждение пароля',
  email: 'Email',
  first_name: 'Имя',
  last_name: 'Фамилия',
  middle_name: 'Отчество',
  phone: 'Телефон',
  address: 'Адрес',
  birth_date: 'Дата рождения',
  education: 'Образование',
  has_academic_degree: 'Учёная степень',
  ticket_number: 'Номер билета',
  new_ticket_number: 'Новый номер билета',
  passport_number: 'Номер паспорта',
  title: 'Название',
  author: 'Автор',
  publisher: 'Издательство',
  year: 'Год издания',
  section: 'Раздел',
  cipher: 'Шифр',
  inventory_number: 'Инвентарный номер',
  book: 'Книга',
  copy: 'Экземпляр',
  hall: 'Читальный зал',
  to_hall: 'Целевой зал',
  reader: 'Читатель',
  number: 'Номер зала',
  name: 'Название зала',
  capacity: 'Вместимость',
  note: 'Примечание',
}

function translateKnownMessage(msg) {
  const text = String(msg)
  if (text === 'Unable to log in with provided credentials.') {
    return 'Неверный логин или пароль.'
  }
  if (text === 'Invalid password.') {
    return 'Неверный текущий пароль.'
  }
  return text
}

/**
 * Извлекает читаемое сообщение об ошибке из ответа Axios / DRF
 * (поддерживает detail, non_field_errors, валидацию полей и сетевые сбои).
 */
export function extractErrorMessage(err) {
  if (!err) {
    return 'Произошла неизвестная ошибка.'
  }
  if (typeof err === 'string') {
    return err
  }

  if (!err.response) {
    if (err.code === 'ECONNABORTED') {
      return 'Превышено время ожидания ответа от сервера.'
    }
    return 'Нет соединения с сервером API. Проверьте, что backend запущен.'
  }

  const { status, data } = err.response

  if (typeof data === 'string' && data.trim()) {
    if (data.trim().startsWith('<')) {
      return `Ошибка сервера (HTTP ${status}).`
    }
    return data.trim().slice(0, 300)
  }

  if (data && typeof data === 'object') {
    if (data.detail) {
      if (Array.isArray(data.detail)) {
        return data.detail.map(translateKnownMessage).join('; ')
      }
      return translateKnownMessage(data.detail)
    }

    if (data.non_field_errors) {
      const list = Array.isArray(data.non_field_errors)
        ? data.non_field_errors
        : [data.non_field_errors]
      return list.map(translateKnownMessage).join('; ')
    }

    const parts = []
    for (const [field, value] of Object.entries(data)) {
      const label = FIELD_LABELS[field] || field
      if (Array.isArray(value)) {
        parts.push(`${label}: ${value.map(translateKnownMessage).join(', ')}`)
      } else if (value && typeof value === 'object') {
        parts.push(`${label}: ${JSON.stringify(value)}`)
      } else if (value !== undefined && value !== null) {
        parts.push(`${label}: ${translateKnownMessage(value)}`)
      }
    }

    if (parts.length > 0) {
      return parts.join('; ')
    }
  }

  const statusMessages = {
    400: 'Некорректные данные запроса (400).',
    401: 'Требуется авторизация (401).',
    403: 'Недостаточно прав для выполнения операции (403).',
    404: 'Запрошенный ресурс не найден (404).',
    409: 'Конфликт данных (409).',
    500: 'Внутренняя ошибка сервера (500).',
  }

  return statusMessages[status] || `Ошибка запроса (HTTP ${status}).`
}

export default api
