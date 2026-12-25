import axios from 'axios'
import { ref } from 'vue'

export const token = ref(localStorage.getItem('token'))
export const user = ref(null)

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/'
})

api.interceptors.request.use(config => {
  if (token.value) {
    config.headers.Authorization = `Token ${token.value}`
  }

  return config
})

export function setToken(value) {
  token.value = value
  user.value = null
  localStorage.setItem('token', value)
}

export function removeToken() {
  token.value = null
  user.value = null
  localStorage.removeItem('token')
}

export async function loadUser() {
  const response = await api.get('auth/users/me/')
  user.value = response.data
}

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      removeToken()
    }

    return Promise.reject(error)
  }
)

export default api