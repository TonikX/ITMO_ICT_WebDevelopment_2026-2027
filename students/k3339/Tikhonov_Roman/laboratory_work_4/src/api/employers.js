import http from './http'

export default {
  list: () => http.get('/api/employers/'),
  get: (id) => http.get(`/api/employers/${id}/`),
  create: (data) => http.post('/api/employers/', data),
  update: (id, data) => http.put(`/api/employers/${id}/`, data),
  remove: (id) => http.delete(`/api/employers/${id}/`)
}
