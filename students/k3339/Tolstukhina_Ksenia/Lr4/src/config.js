export const API_BASE = 'http://localhost:8000'

export const AUTH = {
  register: '/auth/users/',
  login:    '/auth/token/login/',
  logout:   '/auth/token/logout/',
  me:       '/auth/users/me/',
}

export const RESOURCES = {
  clubs:        '/api/clubs/',
  mountains:    '/api/mountains/',
  statuses:     '/api/statuses/',
  incidents:    '/api/incidents/',
  ascents:      '/api/ascents/',
  participants: '/api/participants/',
  climbers:     '/auth/users/',
}