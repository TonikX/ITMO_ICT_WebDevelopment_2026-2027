import axios from 'axios'

export const TOKEN_KEY = 'hotel_api_token'
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000',
  timeout: 10000,
})

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem(TOKEN_KEY)
  if (token && !config.publicRequest && !config.verificationToken) {
    config.headers.Authorization = `Token ${token}`
    config.authToken = token
  }
  return config
})

function invalidateToken(token) {
  if (sessionStorage.getItem(TOKEN_KEY) === token) {
    sessionStorage.removeItem(TOKEN_KEY)
    window.dispatchEvent(new Event('hotel-auth-expired'))
  }
}

api.interceptors.response.use(response => response, async (error) => {
  const config = error.config
  const status = error.response?.status
  if (!config?.authToken || config.skipAuthRecovery) return Promise.reject(error)
  if (status === 401) invalidateToken(config.authToken)
  if (status === 403) {
    // SessionAuthentication стоит первой: неверный токен тоже может дать 403.
    if (config.url === '/auth/current-user/') invalidateToken(config.authToken)
    else {
      try {
        await api.get('/auth/current-user/', { skipAuthRecovery: true, headers: { Authorization: `Token ${config.authToken}` }, verificationToken: config.authToken })
      } catch (checkError) {
        if ([401, 403].includes(checkError.response?.status)) invalidateToken(config.authToken)
      }
    }
  }
  return Promise.reject(error)
})

export function getErrorMessage(error) {
  if (!error.response) return 'Не удалось подключиться к серверу. Попробуйте ещё раз'
  const status = error.response.status
  if (status === 401) return 'Сеанс недействителен. Войдите снова.'
  if (status === 403) return 'Недостаточно прав для просмотра данных'
  if (status === 404) return 'Запись или адрес API не найдены. Обновите страницу.'
  if (status >= 500) return 'Ошибка сервера. Попробуйте позже.'
  const data = error.response.data
  if (Array.isArray(data)) return data.join(' ')
  if (data && typeof data === 'object') {
    const names = {
      room: 'Номер', guests: 'Гости', check_in: 'Дата заселения', planned_check_out: 'Планируемая дата выезда', actual_check_out: 'Фактическая дата выезда', error: 'Ошибка',
      username: 'Имя пользователя', new_username: 'Новое имя пользователя', email: 'Email',
      password: 'Пароль', current_password: 'Текущий пароль', new_password: 'Новый пароль',
      last_name: 'Фамилия', first_name: 'Имя', middle_name: 'Отчество',
      passport_series: 'Серия паспорта', passport_number: 'Номер паспорта',
      arrival_city: 'Город прибытия', hired_on: 'Дата приёма', dismissed_on: 'Дата увольнения',
      year: 'Год', quarter: 'Квартал', non_field_errors: 'Ошибка', detail: 'Ошибка',
    }
    return Object.entries(data).map(([field, messages]) =>
      `${names[field] || field}: ${Array.isArray(messages) ? messages.join(' ') : messages}`,
    ).join(' ')
  }
  return 'Не удалось выполнить запрос.'
}

export default api
