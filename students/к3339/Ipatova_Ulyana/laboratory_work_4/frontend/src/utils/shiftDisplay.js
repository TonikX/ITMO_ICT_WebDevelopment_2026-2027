import { displayDate } from './driverDisplay.js'

export const shiftStatuses = [
  { title: 'Запланирована', value: 'planned', color: 'primary' },
  { title: 'Выполнена', value: 'completed', color: 'success' },
  { title: 'Отменена', value: 'cancelled', color: 'error' },
]

export const shiftReasons = [
  { title: 'Без отклонения', value: '' },
  { title: 'Неисправность автобуса', value: 'bus_breakdown' },
  { title: 'Отсутствие водителя', value: 'driver_absence' },
  { title: 'Другая причина', value: 'other' },
]

const moscowClock = new Intl.DateTimeFormat('sv-SE', {
  timeZone: 'Europe/Moscow',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
})

const moscowOffset = new Intl.DateTimeFormat('en', {
  timeZone: 'Europe/Moscow',
  timeZoneName: 'longOffset',
})

export function shiftStatus(value) {
  const status = shiftStatuses.find(option => option.value === value)
  return status ?? { title: value, color: 'muted' }
}

export function moscowInputTime(instant) {
  return moscowClock.format(new Date(instant)).replace(' ', 'T')
}

export function displayShiftTime(instant) {
  const [date, time] = moscowInputTime(instant).split('T')
  return `${displayDate(date)} ${time}`
}

function offsetAt(instant) {
  const parts = moscowOffset.formatToParts(new Date(instant))
  const zone = parts.find(part => part.type === 'timeZoneName')
  return zone.value.slice(3) || '+00:00'
}

export function moscowTimeForApi(value) {
  const initialOffset = offsetAt(`${value}Z`)
  const offset = offsetAt(`${value}${initialOffset}`)
  return `${value}${offset}`
}

export function moscowDayRange(date) {
  const nextDay = new Date(`${date}T00:00Z`)
  nextDay.setUTCDate(nextDay.getUTCDate() + 1)
  const nextDate = nextDay.toISOString().slice(0, 10)
  return {
    start: Date.parse(moscowTimeForApi(`${date}T00:00`)),
    end: Date.parse(moscowTimeForApi(`${nextDate}T00:00`)),
  }
}
