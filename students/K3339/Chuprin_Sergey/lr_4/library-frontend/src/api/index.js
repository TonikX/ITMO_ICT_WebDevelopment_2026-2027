import axios from 'axios'

// Настроенный http-клиент на наш бэкэнд
const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/',
})

// всегда добавляем токен к отправляемым запросам
// interceptors - перехватчик запросов, выполняется перед отправкой запроса
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')

  if (token) {
    config.headers.Authorization = `Token ${token}`
  }

  return config
})

export default api
