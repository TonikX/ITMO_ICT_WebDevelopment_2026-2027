import axios from 'axios'
import router from '@/router'

const http = axios.create({
  baseURL: 'http://localhost:8000'
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = 'Token ' + token
  }
  return config
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      const name = router.currentRoute.value.name
      if (name !== 'login' && name !== 'register') {
        localStorage.removeItem('token')
        router.push('/login')
      }
    }
    return Promise.reject(error)
  }
)

export default http
