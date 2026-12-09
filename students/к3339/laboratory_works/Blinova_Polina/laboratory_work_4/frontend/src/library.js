export const education = [
  { value: 'primary', label: 'Начальное' }, { value: 'secondary', label: 'Среднее' }, { value: 'higher', label: 'Высшее' },
]

export const statuses = {
  available: 'Доступен', issued: 'Выдан', written_off: 'Списан',
  active: 'Активна', returned: 'Возвращён', lost: 'Утерян',
  initial: 'Начальное состояние', received: 'Приём', transferred: 'Перевод',
  registered: 'Регистрация', reregistered: 'Перерегистрация', deactivated: 'Исключение',
}

export function nameOf(reader) {
  return [reader.last_name, reader.first_name, reader.middle_name].filter(Boolean).join(' ')
}

export function dateTime(value) {
  if (!value) return '—'
  return new Intl.DateTimeFormat('ru', { dateStyle: 'short', timeStyle: 'short', timeZone: 'UTC' }).format(new Date(value))
}

export function text(value) {
  if (typeof value === 'boolean') return value ? 'Да' : 'Нет'
  return value == null || value === '' ? '—' : value
}

export function matches(query, ...values) {
  const tokens = query.trim().toLocaleLowerCase('ru').split(/\s+/).filter(Boolean)
  const combined = values.filter(v => v != null).join(' ').toLocaleLowerCase('ru')
  return tokens.every(token => combined.includes(token))
}

export function filterLoans(loans, { reader = '', book = '', copy = '', status = '', from = '', to = '' }) {
  return loans.filter(loan => {
    const day = loan.issued_at ? new Date(loan.issued_at).toISOString().slice(0, 10) : ''
    return matches(reader, loan.reader_name) && matches(book, loan.book_title)
      && matches(copy, loan.inventory_number) && (!status || loan.status === status)
      && (!from || day >= from) && (!to || (day && day <= to))
  })
}

export function reportCell(day, key, hallId = '') {
  if (!day.data_available) return null
  const scope = hallId === '' ? day.total : day.halls?.find(hall => hall.hall_id === Number(hallId))
  return scope?.[key] ?? null
}

export function sorted(rows, compare, direction = 1) {
  return [...rows].sort((a, b) => direction * compare(a, b))
}
