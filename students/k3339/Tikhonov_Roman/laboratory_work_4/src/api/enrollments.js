import http from './http'

export default {
  list: () => http.get('/api/enrollments/'),
  get: (id) => http.get(`/api/enrollments/${id}/`),
  create: (data) => http.post('/api/enrollments/', data),
  update: (id, data) => http.put(`/api/enrollments/${id}/`, data),
  remove: (id) => http.delete(`/api/enrollments/${id}/`)
}
