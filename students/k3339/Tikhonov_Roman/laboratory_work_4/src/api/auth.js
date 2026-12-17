import http from './http'

export default {
  login: (data) => http.post('/auth/token/login/', data),
  register: (data) => http.post('/auth/users/', data),
  me: () => http.get('/auth/users/me/'),
  updateProfile: (data) => http.patch('/auth/users/me/', data),
  setPassword: (data) => http.post('/auth/users/set_password/', data),
  logout: () => http.post('/auth/token/logout/')
}
