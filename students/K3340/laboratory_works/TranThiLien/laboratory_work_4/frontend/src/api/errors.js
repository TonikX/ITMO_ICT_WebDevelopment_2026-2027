/**
 * Разбор ошибок Django REST Framework.
 *
 * DRF возвращает ошибки в виде:
 *   {"detail": "..."}                          — общая ошибка
 *   {"non_field_errors": ["..."]}              — ошибка валидации объекта
 *   {"field": ["...", "..."]}                  — ошибки конкретных полей
 */

/** Ошибки по полям: { field: 'текст' } — для error-messages в полях формы */
export function fieldErrors(error) {
  const data = error?.response?.data
  if (!data || typeof data !== 'object' || Array.isArray(data)) return {}
  const result = {}
  for (const [key, value] of Object.entries(data)) {
    if (key === 'detail' || key === 'non_field_errors') continue
    result[key] = Array.isArray(value) ? value.join(' ') : String(value)
  }
  return result
}

/** Одна строка с текстом ошибки — для уведомления */
export function errorMessage(error) {
  if (!error?.response) {
    return 'Сервер недоступен. Проверьте, что Django запущен и настроен CORS.'
  }
  const { status, data } = error.response
  if (status === 401) return 'Требуется авторизация.'
  if (status === 403) return 'Недостаточно прав.'
  if (status === 404) return 'Объект не найден.'
  if (data && typeof data === 'object') {
    if (data.detail) return data.detail
    if (data.non_field_errors) return data.non_field_errors.join(' ')
    const parts = Object.entries(data).map(([key, value]) =>
      `${key}: ${Array.isArray(value) ? value.join(' ') : value}`,
    )
    if (parts.length) return parts.join('; ')
  }
  return `Ошибка сервера (${status}).`
}
