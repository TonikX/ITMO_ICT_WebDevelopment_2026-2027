import axios from 'axios'
import { clearToken, getToken } from '@/auth'

const http = axios.create({
  baseURL: 'http://localhost:8000'
})

http.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      clearToken()
    }
    return Promise.reject(error)
  }
)

export default http
