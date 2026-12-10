import { reactive } from 'vue'
import { api, errorMessage } from './session.js'

export const hotel = (path) => 'hotel/' + path + '/'
export async function list(resource) {
  const rows = []
  let page = 1
  while (true) {
    const { data } = await api.get(hotel(resource), { params: { page } })
    rows.push(...data.results)
    if (!data.next) return rows
    page++
  }
}
export async function report(name, params = {}) {
  const { data } = await api.get(hotel('analytics/' + name), { params })
  return data
}
export function useRequest() {
  const state = reactive({ busy: false, error: '', message: '' })
  async function run(action, message = '') {
    if (state.busy) return
    state.busy = true
    state.error = state.message = ''
    try {
      await action()
      state.message = message
    } catch (error) {
      state.error = errorMessage(error)
    } finally {
      state.busy = false
    }
  }
  return { state, run }
}
export const nameOf = (person) =>
  [person.last_name, person.first_name, person.patronymic].filter(Boolean).join(' ')
export const money = (value) =>
  Number(value).toLocaleString('ru-RU', { style: 'currency', currency: 'RUB' })
export const hotelDay = () =>
  new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Moscow' }).format(new Date())
export const moment = (value) =>
  new Date(value).toLocaleString('ru-RU', {
    timeZone: 'Europe/Moscow',
    dateStyle: 'short',
    timeStyle: 'short',
  })
