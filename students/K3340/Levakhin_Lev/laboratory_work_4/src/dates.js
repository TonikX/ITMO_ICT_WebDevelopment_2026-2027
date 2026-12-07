const day = new Intl.DateTimeFormat('ru-RU', { timeZone: 'Europe/Moscow' })
const time = new Intl.DateTimeFormat('ru-RU', {
  dateStyle: 'short', timeStyle: 'short', timeZone: 'Europe/Moscow',
})

export const displayDate = value => value ? day.format(new Date(value)) : '—'
export const displayDateTime = value => value ? time.format(new Date(value)) : 'Открытый период'
