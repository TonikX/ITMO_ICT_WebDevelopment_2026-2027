import test from 'node:test'
import assert from 'node:assert/strict'
import { formatData } from '../src/catalog.js'

const data = {
  authors:[{id:1,full_name:'А. Стругацкий'},{id:2,full_name:'Б. Стругацкий'}],
  books:[{id:21,title:'Пикник на обочине',cipher:'Ф-1',authors:[1,2]}],
  halls:[{id:1,name:'Общий',hall_number:'101'}],
  copies:[{id:1,book:21,hall:1},{id:2,book:21,hall:1},{id:3,book:21,hall:null,written_off_at:'2026-04-04'}],
  readers:[{id:1,first_name:'Иван',last_name:'Примеров',ticket_number:'А',hall:1},{id:2,excluded_at:'2026-03-01'}],
  'readers/expired':[{id:1}],
  loans:[{id:9,copy:1,reader:1},{id:10,copy:2,reader:1,closed_at:'2026-01-03',close_reason:'returned'}]
}
test('Книга со всеми авторами',()=>assert.equal(formatData(data).rows.books[0].by,'А. Стругацкий, Б. Стругацкий'))
test('Возвращённую книгу можно выдать, занятую и списанную нельзя',()=>{
  const {choices,rows}=formatData(data)
  assert.deepEqual(choices.copy.map(x=>x.value),[2])
  assert.deepEqual(choices.reader.map(x=>x.value),[1])
  assert.equal(rows.loans[0].status,'Возврат')
})
test('Фонд и регистрация',()=>{
  const {rows}=formatData(data)
  assert.equal(rows.halls[0].stock,2)
  assert.equal(rows.halls[0].members,1)
  assert.equal(rows.readers[0].status,'Более года')
})
