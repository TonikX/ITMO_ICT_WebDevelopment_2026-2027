export function today() {
  // Дата в формате поля input type="date", в часовом поясе сервера.
  return new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Moscow' })
}

export function driverName(driver) {
  if (!driver) return '—'
  return [driver.last_name, driver.first_name, driver.middle_name].filter(Boolean).join(' ')
}

export const results = {
  planned: 'Запланирована',
  operated: 'Выполнена',
  cancelled: 'Отменена'
}
