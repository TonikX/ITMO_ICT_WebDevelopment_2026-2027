import axios from 'axios'

const apiClient = axios.create({
  baseURL: import.meta.env?.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  timeout: 10000,
  headers: {
    Accept: 'application/json',
  },
})

function getErrorMessage(error) {
  if (!error.response) {
    return 'Не удалось связаться с сервером. Проверьте соединение и повторите запрос.'
  }

  const status = error.response.status

  if (status === 400) {
    return 'Проверьте введённые данные.'
  } else if (status === 401) {
    return 'Для выполнения запроса войдите в систему.'
  } else if (status === 403) {
    return 'У вас недостаточно прав для выполнения операции.'
  } else if (status === 404) {
    return 'Запрашиваемые данные не найдены.'
  } else if (status >= 500) {
    return 'Ошибка на стороне сервера. Попробуйте позже.'
  }

  return 'Не удалось выполнить запрос.'
}

export function connectAuth(auth, onSessionExpired) {
  const apiOrigin = new URL(apiClient.defaults.baseURL, window.location.origin).origin

  apiClient.interceptors.request.use(function addToken(config) {
    const url = new URL(apiClient.getUri(config), window.location.origin)
    const path = url.pathname.replace(/\/$/, '')
    const isPublicPost = config.method === 'post' &&
      (path.endsWith('/auth/token/login') || path.endsWith('/auth/users'))

    if (auth.token && url.origin === apiOrigin && !isPublicPost) {
      config.headers.set('Authorization', `Token ${auth.token}`)
    }

    return config
  })

  apiClient.interceptors.response.use(undefined, function handleResponseError(error) {
    error.userMessage = getErrorMessage(error)
    const authorization = error.config?.headers?.get('Authorization')

    if (error.response?.status === 401 && auth.token && authorization === `Token ${auth.token}`) {
      auth.clearSession()
      onSessionExpired()
    }

    return Promise.reject(error)
  })
}

export default apiClient
