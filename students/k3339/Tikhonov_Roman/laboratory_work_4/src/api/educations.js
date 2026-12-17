import http from './http'

export default {
  list: () => http.get('/api/educations/'),
  get: (id) => http.get(`/api/educations/${id}/`),
  create: (data) => http.post('/api/educations/', data),
  update: (id, data) => http.put(`/api/educations/${id}/`, data),
  remove: (id) => http.delete(`/api/educations/${id}/`)
}
