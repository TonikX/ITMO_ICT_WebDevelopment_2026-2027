import axios from 'axios'

const api = axios.create({ baseURL: 'http://localhost:8000/api/' })

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = 'Token ' + token
  return config
})

export function errorText(error) {
  if (!error.response) return 'Нет связи с сервером. Проверьте запуск Django'
  if (error.response.status === 401) {
    localStorage.removeItem('token')
    window.location.replace('/login')
    return 'Войдите снова'
  }
  const data = error.response.data
  if (typeof data === 'string') return 'Ошибка сервера'
  return Object.values(data).flat().join(' ')
}

export function guestName(guest) {
  if (!guest) return ''
  return [guest.last_name, guest.first_name, guest.middle_name].join(' ')
}

export function occupied(stays, room, start, end) {
  return stays.some(stay => stay.room_id === room &&
    stay.check_in_date < stay.check_out_date &&
    stay.check_in_date < end && stay.check_out_date > start)
}

export default api
