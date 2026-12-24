export const statuses = {
  planned: 'Запланировано', active: 'В процессе',
  completed: 'Завершено', cancelled: 'Отменено'
}

const format = new Intl.DateTimeFormat('ru-RU', {
  timeZone: 'Europe/Moscow', year: 'numeric', month: '2-digit',
  day: '2-digit', hour: '2-digit', minute: '2-digit'
})

export function dateTime(value) {
  return value ? format.format(new Date(value)).trim() : 'Нет данных'
}

export function inputTime(value) {
  if (!value) return ''
  const parts = Object.fromEntries(format.formatToParts(new Date(value)).map(p => [p.type, p.value]))
  return parts.year + '-' + parts.month + '-' + parts.day + 'T' + parts.hour + ':' + parts.minute
}

export function moscowTime(value) {
  return value + ':00+03:00'
}

export function duration(minutes) {
  if (minutes == null) return 'Нет данных'
  const days = Math.floor(minutes / 1440)
  const hours = Math.floor(minutes % 1440 / 60)
  return [days && days + ' дн.', hours && hours + ' ч', minutes % 60 && minutes % 60 + ' мин']
    .filter(Boolean).join(' ') || '0 мин'
}

export function outcome(flag) {
  if (flag == null) return 'Нет результата'
  return flag ? 'Вершина достигнута' : 'Вершина не достигнута'
}

export function selectedFields(source, fields) {
  return Object.fromEntries(fields.map(key => [key, source[key] ?? null]))
}
