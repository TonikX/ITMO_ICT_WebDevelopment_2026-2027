import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

export async function getAll(url, params = {}) {
  const items = []
  let next = url
  let currentParams = params
  while (next) {
    const { data } = await api.get(next, { params: currentParams })
    if (Array.isArray(data)) return data
    items.push(...(data.results || []))
    next = data.next
    currentParams = {}
  }
  return items
}

export default api
