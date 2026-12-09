import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createWarrior, filterWarriors, parseWarriors } from './warriors.js'

const data = JSON.parse(readFileSync(new URL('./warriors.json', import.meta.url), 'utf8'))
test('поиск игнорирует пробелы по краям и регистр', () => {
  assert.deepEqual(filterWarriors(data, '  АННА ').map(row => row.name), ['Анна'])
  assert.deepEqual(filterWarriors(data, ' '), data)
  assert.deepEqual(filterWarriors(data, 'Мария'), [])
})
test('валидный JSON-список, невалидные данные и неуникальные ID', () => {
  assert.equal(parseWarriors(data).length, 3)
  assert.throws(() => parseWarriors([data[0], data[0]]))
  assert.throws(() => parseWarriors({}))
})
test('создание учитывает пробелы, пустой ввод и допустимые расы', () => {
  assert.deepEqual(createWarrior(4, ' Лада ', 'd'), { id: 4, name: 'Лада', race: 'd' })
  assert.throws(() => createWarrior(5, ' ', 's'))
  assert.throws(() => createWarrior(5, 'Лада', 'x'))
})
