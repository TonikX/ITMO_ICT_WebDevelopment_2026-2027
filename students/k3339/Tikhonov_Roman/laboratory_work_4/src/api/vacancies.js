import http from './http'

export default {
  list: () => http.get('/api/vacancies/'),
  get: (id) => http.get(`/api/vacancies/${id}/`),
  create: (data) => http.post('/api/vacancies/', data),
  update: (id, data) => http.put(`/api/vacancies/${id}/`, data),
  remove: (id) => http.delete(`/api/vacancies/${id}/`)
}
