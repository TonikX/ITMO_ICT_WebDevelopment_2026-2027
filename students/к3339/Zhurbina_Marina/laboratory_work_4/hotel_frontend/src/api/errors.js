export function errorText(e) {
  if (!e.response) {
    return 'Сервер недоступен. Проверьте, что Django запущен на порту 8000.'
  }
  const data = e.response.data
  if (typeof data === 'string') {
    return data
  }
  return Object.entries(data)
    .map(([field, messages]) => `${field}: ${messages.join(', ')}`)
    .join('; ')
}
