import axios from 'axios'

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('airport_auth_token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

export function unwrapList(data) {
  return Array.isArray(data) ? data : data?.results || []
}

export function extractApiError(err, fallback = 'Произошла ошибка при обращении к серверу') {
  const data = err?.response?.data
  if (!data) return err?.message || fallback
  if (typeof data === 'string') return data
  if (data.detail) return data.detail
  if (Array.isArray(data.non_field_errors)) return data.non_field_errors.join(' ')
  const messages = []
  for (const [key, val] of Object.entries(data)) {
    const text = Array.isArray(val) ? val.join(', ') : String(val)
    messages.push(`${key}: ${text}`)
  }
  return messages.join(' | ') || fallback
}

export const authApi = {
  register: (payload) => apiClient.post('/auth/users/', payload),
  login: (payload) => apiClient.post('/auth/token/login/', payload),
  logout: () => apiClient.post('/auth/token/logout/'),
  getMe: () => apiClient.get('/auth/users/me/'),
  updateMe: (payload) => apiClient.patch('/auth/users/me/', payload),
  setPassword: (payload) => apiClient.post('/auth/users/set_password/', payload)
}

export const airportApi = {
  // Flights & nested
  getFlightsNested: (params) => apiClient.get('/api/flights/nested/', { params }),
  getFlightNested: (id) => apiClient.get(`/api/flights/${id}/nested/`),
  createFlight: (payload) => apiClient.post('/api/flights/', payload),
  updateFlight: (id, payload) => apiClient.patch(`/api/flights/${id}/`, payload),
  deleteFlight: (id) => apiClient.delete(`/api/flights/${id}/`),
  getFlightAvailableSeats: (id) => apiClient.get(`/api/analytics/flight-seats/${id}/`),

  // Transit stops & crew admissions
  createTransitStop: (payload) => apiClient.post('/api/transit-stops/', payload),
  deleteTransitStop: (id) => apiClient.delete(`/api/transit-stops/${id}/`),
  createCrewAdmission: (payload) => apiClient.post('/api/crew-admissions/', payload),
  updateCrewAdmission: (id, payload) => apiClient.patch(`/api/crew-admissions/${id}/`, payload),
  deleteCrewAdmission: (id) => apiClient.delete(`/api/crew-admissions/${id}/`),

  // Airlines, AircraftTypes, Aircrafts
  getAirlines: () => apiClient.get('/api/airlines/'),
  getAirlinesNested: () => apiClient.get('/api/airlines/nested/'),
  getAircraftTypes: () => apiClient.get('/api/aircraft-types/'),
  getAircrafts: (params) => apiClient.get('/api/aircrafts/', { params }),
  createAircraft: (payload) => apiClient.post('/api/aircrafts/', payload),
  updateAircraft: (id, payload) => apiClient.patch(`/api/aircrafts/${id}/`, payload),
  deleteAircraft: (id) => apiClient.delete(`/api/aircrafts/${id}/`),

  // Employees + hire/fire
  getEmployees: (params) => apiClient.get('/api/employees/', { params }),
  createEmployee: (payload) => apiClient.post('/api/employees/', payload),
  updateEmployee: (id, payload) => apiClient.patch(`/api/employees/${id}/`, payload),
  deleteEmployee: (id) => apiClient.delete(`/api/employees/${id}/`),
  fireEmployee: (id) => apiClient.post(`/api/employees/${id}/fire/`),
  hireEmployee: (id) => apiClient.post(`/api/employees/${id}/hire/`),

  // Routes & Crews (M2M)
  getRoutesNested: () => apiClient.get('/api/routes/nested/'),
  createRoute: (payload) => apiClient.post('/api/routes/', payload),
  updateRoute: (id, payload) => apiClient.patch(`/api/routes/${id}/`, payload),
  deleteRoute: (id) => apiClient.delete(`/api/routes/${id}/`),
  getCrewsNested: () => apiClient.get('/api/crews/nested/'),
  createCrew: (payload) => apiClient.post('/api/crews/', payload),
  addCrewMember: (payload) => apiClient.post('/api/crew-members/', payload),
  removeCrewMember: (id) => apiClient.delete(`/api/crew-members/${id}/`),

  // Analytics (Variant 14)
  getMostFrequentAircraftType: (routeId) =>
    apiClient.get('/api/analytics/most-frequent-aircraft-type/', {
      params: routeId ? { route_id: routeId } : {}
    }),
  getUnderfilledRoutes: (percent = 50) =>
    apiClient.get('/api/analytics/underfilled-routes/', { params: { percent } }),
  getAircraftsInRepair: () => apiClient.get('/api/analytics/aircrafts-in-repair/'),
  getAirlineEmployeesCount: (airlineId) =>
    apiClient.get('/api/analytics/airline-employees-count/', {
      params: airlineId ? { airline_id: airlineId } : {}
    }),
  getOwnerFleetReport: () => apiClient.get('/api/analytics/owner-fleet-report/')
}

export default apiClient
