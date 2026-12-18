# Работа с эндпоинтами

Запросы делаются через библиотеку `axios`. Django сервер из ЛР №3 хостится на `http://localhost:8000`. Модуль `api` работает с токеном авторизации.

```js
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000',
})

let refreshPromise = null

function expireAuthentication() {
  localStorage.removeItem('access')
  localStorage.removeItem('refresh')
  window.dispatchEvent(new Event('auth:expired'))
}

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access')
  if (token) {
    config.headers.Authorization = `JWT ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const request = error.config
    if (error.response?.status !== 401 || !request) {
      return Promise.reject(error)
    }

    const url = request.url?.split('?')[0]
    if (url === '/auth/jwt/create/' || url === '/auth/users/') {
      return Promise.reject(error)
    }

    if (request._retry) {
      expireAuthentication()
      return Promise.reject(error)
    }

    request._retry = true
    const refresh = localStorage.getItem('refresh')
    if (!refresh) {
      expireAuthentication()
      return Promise.reject(error)
    }

    try {
      if (!refreshPromise) {
        refreshPromise = axios
          .post(`${api.defaults.baseURL}/auth/jwt/refresh/`, { refresh })
          .then(({ data }) => {
            if (!data.access) {
              throw new Error('Refresh response did not include an access token.')
            }
            localStorage.setItem('access', data.access)
            if (data.refresh) {
              localStorage.setItem('refresh', data.refresh)
            }
            return data.access
          })
          .finally(() => {
            refreshPromise = null
          })
      }

      const access = await refreshPromise
      request.headers.Authorization = `JWT ${access}`
      return api(request)
    } catch (refreshError) {
      expireAuthentication()
      return Promise.reject(refreshError)
    }
  },
)

export default api
```
