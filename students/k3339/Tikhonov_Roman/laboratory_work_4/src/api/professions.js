import http from './http'

export default {
  list: () => http.get('/api/professions/'),
  get: (id) => http.get(`/api/professions/${id}/`),
  create: (data) => http.post('/api/professions/', data),
  update: (id, data) => http.put(`/api/professions/${id}/`, data),
  remove: (id) => http.delete(`/api/professions/${id}/`)
}
