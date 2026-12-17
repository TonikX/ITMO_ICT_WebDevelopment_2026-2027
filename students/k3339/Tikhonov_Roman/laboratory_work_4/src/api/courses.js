import http from './http'

export default {
  list: () => http.get('/api/courses/'),
  get: (id) => http.get(`/api/courses/${id}/`),
  create: (data) => http.post('/api/courses/', data),
  update: (id, data) => http.put(`/api/courses/${id}/`, data),
  remove: (id) => http.delete(`/api/courses/${id}/`)
}
