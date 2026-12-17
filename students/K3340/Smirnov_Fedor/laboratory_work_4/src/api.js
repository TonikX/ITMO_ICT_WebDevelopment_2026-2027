import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8001'
})

api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('fleetToken')
  if (token) config.headers.Authorization = 'Token ' + token
  return config
})

export function errorMessage(error) {
  const response = error.response
  if (!response) return 'Нет связи с сервером. Проверьте запуск Django и настройку CORS.'
  if (response.status === 401 && sessionStorage.getItem('fleetToken')) {
    sessionStorage.removeItem('fleetToken')
    window.location.replace('/login')
  }
  if (response.status === 403) return 'Для работы с автопарком нужны права сотрудника.'
  if (typeof response.data === 'object' && response.data) {
    return Object.values(response.data).flat().join(' ')
  }
  return 'Ошибка сервера (HTTP ' + response.status + ').'
}

// При редактировании передаём идентификатор существующей записи.
export function saveRecord(url, id, fields) {
  if (id) return api.patch(url + id + '/', fields)
  return api.post(url, fields)
}
