import test from 'node:test'
import assert from 'node:assert/strict'
import { filterLoans, matches, nameOf, reportCell, sorted, text } from '../src/library.js'

test('поиск по ФИО и билету учитывает несколько слов и регистр', () => {
  assert.equal(matches('  примерова  д-004 ', 'Примерова Дана', 'Д-004'), true)
  assert.equal(matches('примерова д-005', 'Примерова Дана', 'Д-004'), false)
})

test('полное имя формируется без пустого отчества', () => {
  assert.equal(nameOf({ first_name: 'Дана', last_name: 'Примерова', middle_name: '' }), 'Примерова Дана')
})

test('отсутствие исторических данных отличается от фактического нуля', () => {
  assert.equal(reportCell({ data_available: false, total: { books_count: 0 } }, 'books_count'), null)
  assert.equal(reportCell({ data_available: true, total: { books_count: 0 } }, 'books_count'), 0)
  assert.equal(text(null), '—')
  assert.equal(text(0), 0)
})

test('неполный день сохраняет доступные данные выбранного зала', () => {
  const day = { data_available: true, is_partial_day: true, halls: [{ hall_id: 3, readers_count: 2 }] }
  assert.equal(reportCell(day, 'readers_count', 3), 2)
  assert.equal(reportCell(day, 'readers_count', 7), null)
})

test('сортировка создаёт копию и поддерживает оба направления', () => {
  const rows = [3, 1, 2]
  assert.deepEqual(sorted(rows, (a, b) => a - b), [1, 2, 3])
  assert.deepEqual(sorted(rows, (a, b) => a - b, -1), [3, 2, 1])
  assert.deepEqual(rows, [3, 1, 2])
})


test('фильтры выдач действуют независимо, период рассчитывается в UTC', () => {
  const row = { reader_name: 'Учебный читатель', book_title: 'Атлас 42', inventory_number: 'N-17', status: 'active', issued_at: '2026-03-01T00:15:00+03:00' }
  assert.deepEqual(filterLoans([row], { reader: '42' }), [])
  assert.deepEqual(filterLoans([row], { book: 'N-17' }), [])
  assert.deepEqual(filterLoans([row], { reader: 'Учебный', book: '42', copy: 'N-17', status: 'active', from: '2026-02-28', to: '2026-02-28' }), [row])
  assert.deepEqual(filterLoans([row], { from: '2026-03-01' }), [])
  assert.deepEqual(filterLoans([row], { status: 'returned' }), [])
})
