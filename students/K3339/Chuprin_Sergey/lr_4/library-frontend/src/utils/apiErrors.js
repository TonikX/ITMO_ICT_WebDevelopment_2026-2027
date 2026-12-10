export function getApiError(error) {
  const data = error.response?.data

  if (!error.response) {
    return 'Не удалось соединиться с сервером'
  }

  if (typeof data === 'string') {
    return 'Ошибка сервера'
  }

  if (data && typeof data === 'object') {
    return Object.entries(data)
      .map(([field, messages]) => {
        return `${field}: ${Array.isArray(messages)
          ? messages.join(', ')
          : messages}`
      })
      .join('\n')
  }

  return 'Произошла неизвестная ошибка'
}
