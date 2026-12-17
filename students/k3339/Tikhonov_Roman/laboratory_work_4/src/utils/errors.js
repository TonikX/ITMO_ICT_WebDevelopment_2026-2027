export function errorMessages(error) {
  if (!error.response) {
    return ['Сервер недоступен. Проверьте backend и CORS.']
  }
  const data = error.response.data
  if (typeof data === 'string') {
    return [data]
  }
  if (data.detail) {
    return [data.detail]
  }
  if (data.non_field_errors) {
    return [...data.non_field_errors]
  }
  const messages = []
  for (const field in data) {
    const value = data[field]
    if (Array.isArray(value)) {
      messages.push(field + ': ' + value.join('; '))
    } else {
      messages.push(field + ': ' + value)
    }
  }
  return messages
}
