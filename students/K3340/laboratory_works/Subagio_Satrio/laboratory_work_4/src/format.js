export const STATUS_LABELS = {
  new: 'Новая',
  concluded: 'Заключён договор',
  in_progress: 'В работе',
  completed: 'Выполнена',
  cancelled: 'Отменена',
}

export const STATUS_OPTIONS = Object.entries(STATUS_LABELS).map(([value, title]) => ({
  value,
  title,
}))

export function money(value) {
  return Number(value || 0).toLocaleString('ru-RU', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

export function errorText(error) {
  if (error.response?.data) {
    return `Ошибка ${error.response.status}: ${JSON.stringify(error.response.data)}`
  }
  return 'Сервер недоступен. Проверьте, что backend запущен, и настройки CORS.'
}

export function today() {
  return new Date().toISOString().slice(0, 10)
}

export function currentYear() {
  return new Date().getFullYear()
}

export function currentQuarter() {
  return Math.floor(new Date().getMonth() / 3) + 1
}
