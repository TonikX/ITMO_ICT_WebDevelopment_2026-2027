export const SEASONS = [
  { value: 'winter', title: 'Зима' },
  { value: 'spring', title: 'Весна' },
  { value: 'summer', title: 'Лето' },
  { value: 'autumn', title: 'Осень' },
]

export const REMOVAL_REASONS = [
  { value: 'sold', title: 'Продана' },
  { value: 'deceased', title: 'Пала' },
  { value: 'culled', title: 'Выбракована' },
  { value: 'other', title: 'Другая причина' },
]

export const ROLES = { director: 'Директор', worker: 'Работник' }

export function label(list, value) {
  return list.find((item) => item.value === value)?.title ?? value ?? '—'
}

export function formatDate(value) {
  if (!value) return '—'
  const [year, month, day] = String(value).slice(0, 10).split('-')
  return `${day}.${month}.${year}`
}

export function formatNumber(value, digits = 0) {
  if (value === null || value === undefined || value === '') return '—'
  return Number(value).toLocaleString('ru-RU', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

// Клетка в виде «Цех 1 · ряд 2 · клетка 3».
export function cageLabel(cage) {
  if (!cage) return '—'
  return `Цех ${cage.workshop_number} · ряд ${cage.row_number} · клетка ${cage.cage_number}`
}

export function today() {
  const now = new Date()
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000)
  return local.toISOString().slice(0, 10)
}

// Последний завершённый месяц в формате YYYY-MM — как значение по умолчанию у аналитики.
export function previousMonth() {
  const now = new Date()
  const date = new Date(now.getFullYear(), now.getMonth() - 1, 1)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
}

export function isActiveOn(start, end, day = today()) {
  return start <= day && (!end || end >= day)
}
