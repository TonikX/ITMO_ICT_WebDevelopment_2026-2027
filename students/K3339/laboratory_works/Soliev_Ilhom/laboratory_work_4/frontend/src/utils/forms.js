import { errorText } from '@/api/http'
import { notify } from '@/stores/notify'

export const rules = {
  required: (value) => (value !== null && value !== undefined && value !== '') || 'Обязательное поле',
  nonNegative: (value) => value === '' || value === null || Number(value) >= 0 || 'Не меньше 0',
  positive: (value) => Number(value) > 0 || 'Больше 0',
}

// Состояние одного диалога: открыт ли он, данные формы, ошибка и флаг сохранения.
export function dialogState(defaults = {}) {
  return { open: false, form: { ...defaults }, error: '', loading: false, defaults }
}

export function openDialog(dialog, values = {}) {
  dialog.form = { ...dialog.defaults, ...values }
  dialog.error = ''
  dialog.open = true
}

// Выполняет запрос диалога; при успехе закрывает его и показывает уведомление.
export async function submitDialog(dialog, action, message) {
  dialog.loading = true
  dialog.error = ''
  try {
    await action(dialog.form)
    dialog.open = false
    if (message) notify(message)
    return true
  } catch (error) {
    dialog.error = errorText(error)
    return false
  } finally {
    dialog.loading = false
  }
}

// Убирает пустые строки, чтобы необязательные поля уходили на сервер как null.
export function clean(form) {
  return Object.fromEntries(Object.entries(form).map(([key, value]) => [key, value === '' ? null : value]))
}

export function dayBefore(isoDate) {
  const date = new Date(`${isoDate}T00:00:00`)
  date.setDate(date.getDate() - 1)
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000)
  return local.toISOString().slice(0, 10)
}
