import http from './http'

export default {
  list: () => http.get('/api/applicants/'),
  get: (id) => http.get(`/api/applicants/${id}/`),
  create: (data) => http.post('/api/applicants/', data),
  update: (id, data) => http.put(`/api/applicants/${id}/`, data),
  remove: (id) => http.delete(`/api/applicants/${id}/`)
}
