import http from './http'

export default {
  list: () => http.get('/api/applications/'),
  get: (id) => http.get(`/api/applications/${id}/`),
  create: (data) => http.post('/api/applications/', data),
  update: (id, data) => http.put(`/api/applications/${id}/`, data),
  patch: (id, data) => http.patch(`/api/applications/${id}/`, data),
  remove: (id) => http.delete(`/api/applications/${id}/`)
}
