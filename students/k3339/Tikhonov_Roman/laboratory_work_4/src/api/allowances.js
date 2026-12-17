import http from './http'

export default {
  list: () => http.get('/api/allowances/'),
  get: (id) => http.get(`/api/allowances/${id}/`),
  create: (data) => http.post('/api/allowances/', data),
  update: (id, data) => http.put(`/api/allowances/${id}/`, data),
  patch: (id, data) => http.patch(`/api/allowances/${id}/`, data),
  remove: (id) => http.delete(`/api/allowances/${id}/`)
}
