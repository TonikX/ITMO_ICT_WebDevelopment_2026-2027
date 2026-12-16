const translations = {
  'Unable to log in with provided credentials.': 'Неверный логин или пароль.',
  'Invalid password.': 'Неправильно введён текущий пароль.',
  'A user with that username already exists.': 'Пользователь с таким логином уже существует.',
  'Enter a valid email address.': 'Введите корректный адрес электронной почты.',
  'This field is required.': 'Заполните это поле.',
  'This field may not be blank.': 'Заполните это поле.',
  'Unable to create account.': 'Не удалось создать учётную запись.',
}

function readMessages(value, fallback) {
  const messages = Array.isArray(value) ? value : [value]
  const result = []

  for (const text of messages) {
    if (typeof text !== 'string' || !text.trim()) {
      continue
    }

    if (Object.hasOwn(translations, text)) {
      result.push(translations[text])
    } else if (/[а-яё]/i.test(text)) {
      result.push(text)
    } else if (!result.includes(fallback)) {
      result.push(fallback)
    }
  }

  return result
}

export function readFormErrors(error, fieldFallbacks, generalFallback = '') {
  const fields = {}
  const data = error.response?.data
  const fallback = generalFallback || error.userMessage || 'Не удалось выполнить запрос.'

  if (error.response?.status !== 400 || !data || typeof data !== 'object') {
    return { fields, message: error.userMessage || fallback }
  }

  for (const field of Object.keys(fieldFallbacks)) {
    const messages = readMessages(data[field], fieldFallbacks[field])
    if (messages.length > 0) {
      fields[field] = messages
    }
  }

  const general = readMessages(data.non_field_errors ?? data.detail ?? data, fallback)
  if (general.length > 0) {
    return { fields, message: general.join(' ') }
  }

  if (Object.keys(fields).length > 0) {
    return { fields, message: '' }
  }

  return { fields, message: fallback }
}
