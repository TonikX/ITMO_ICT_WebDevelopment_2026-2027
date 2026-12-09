import assert from 'node:assert/strict'
import test from 'node:test'
import { api, configureSession, list, messageForError, save } from '../src/api.js'

function response(config, data) {
  return { data, status: 200, statusText: 'OK', headers: {}, config }
}

test('добавление токена, его исключение из публичного запроса и блокировка чужого origin', async () => {
  const calls = []
  api.defaults.adapter = async config => {
    calls.push({ token: config.headers.get('Authorization'), url: config.url })
    return response(config, {})
  }
  configureSession('synthetic-token')
  await api.get('books/')
  await save('post', 'auth/token/login/', {}, { anonymous: true })
  await assert.rejects(api.get('https://outside.invalid/api/books/'), /Недопустимый адрес/)
  assert.deepEqual(calls, [
    { token: 'Token synthetic-token', url: 'books/' },
    { token: undefined, url: 'auth/token/login/' },
  ])
})

test('несколько страниц содержат все записи и чужая ссылка не получает токен', async () => {
  api.defaults.adapter = async config => response(config, config.url.includes('page')
    ? { results: [{ id: 2 }], next: null }
    : { results: [{ id: 1 }], next: '?page=2' })
  assert.deepEqual(await list('books/'), [{ id: 1 }, { id: 2 }])
  api.defaults.adapter = async config => response(config, { results: [], next: 'http://outside.invalid/api/books/?page=2' })
  await assert.rejects(list('books/'), /следующей страницы/)
})

test('ошибка 401 закрывает активный сеанс, 403 не закрывает', async () => {
  let expired = 0
  configureSession('synthetic-token', () => { expired += 1 })
  for (const status of [403, 401]) {
    api.defaults.adapter = async config => {
      throw Object.assign(new Error('HTTP ' + status), { config, response: { status } })
    }
    await assert.rejects(api.get('books/'))
    assert.equal(expired, status === 401 ? 1 : 0)
  }
  configureSession('')
})

test('пользовательские сообщения охватывают ошибки полей, прав, поиска и сети', () => {
  const format = (status, data) => messageForError({ response: { status, data } }, { cipher: 'Шифр' })
  assert.match(format(400, { cipher: ['Повтор.'] }), /Шифр — Повтор/)
  assert.match(format(401), /Войдите/)
  assert.match(format(403), /Librarians/)
  assert.match(format(404), /не найдены/)
  assert.match(messageForError({ config: {} }), /Сервер недоступен/)
})
