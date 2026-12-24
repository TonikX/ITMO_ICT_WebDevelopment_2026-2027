import axios from 'axios'

const http = axios.create({
  baseURL: 'http://localhost:8000',
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

export default http