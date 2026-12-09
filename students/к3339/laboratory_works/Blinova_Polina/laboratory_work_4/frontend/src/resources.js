import { education, nameOf, statuses, text } from './library.js'

const field = (key, label, max, required = true) => ({ key, label, max, required })
const number = (key, label, min) => ({ key, label, type: 'number', min, required: true })
export const hallField = { key: 'hall', label: 'Читальный зал', type: 'select', source: 'halls', required: true }
export const ticketField = field('ticket_number', 'Читательский билет', 30)
const readerFields = [
  field('last_name', 'Фамилия', 50), field('first_name', 'Имя', 50), field('middle_name', 'Отчество', 50, false),
  field('passport', 'Номер паспорта', 20), { key: 'birth_date', label: 'Дата рождения', type: 'date', required: true },
  field('address', 'Адрес', 300), field('phone', 'Телефон', 30),
  { key: 'education', label: 'Образование', type: 'select', options: education, required: true },
  field('academic_degree', 'Учёная степень', 100, false),
]
const inventoryField = field('inventory_number', 'Инвентарный номер', 50)
const col = (key, label, display) => ({ key, label, display })

export const resources = {
  halls: {
    title: 'Читальные залы', singular: 'Читальный зал', add: 'Добавить зал',
    fields: [field('hall_number', 'Номер зала', 20), field('name', 'Название', 120), number('capacity', 'Вместимость', 1)],
    columns: [col('hall_number', 'Номер'), col('name', 'Название'), col('capacity', 'Вместимость'),
      col('active_readers', 'Активных читателей'), col('total_copies', 'Экземпляров в фонде')],
    search: row => [row.hall_number, row.name],
  },
  readers: {
    title: 'Читатели', singular: 'Читатель', add: 'Записать читателя',
    fields: readerFields, createFields: [ticketField, hallField, ...readerFields],
    columns: [col('ticket_number', 'Билет'), col('last_name', 'ФИО', nameOf), col('hall_name', 'Читальный зал'),
      col('is_active', 'Статус', row => row.is_active ? 'Активен' : 'Исключён'), col('active_loans_count', 'Активных выдач')],
    search: row => [row.ticket_number, nameOf(row)],
  },
  books: {
    title: 'Каталог книг', singular: 'Книга', add: 'Добавить книгу',
    fields: [field('title', 'Название', 300), field('authors', 'Авторы', 300), field('publisher', 'Издательство', 200),
      number('year', 'Год издания', 1), field('section', 'Раздел', 120), field('cipher', 'Шифр', 50)],
    columns: [col('cipher', 'Шифр'), col('title', 'Название'), col('authors', 'Авторы'), col('publisher', 'Издательство'),
      col('year', 'Год'), col('section', 'Раздел'), col('total_copies', 'В фонде'), col('available_copies', 'Доступно')],
    search: row => [row.title, row.authors, row.publisher, row.section, row.cipher, row.year],
  },
  copies: {
    title: 'Экземпляры', singular: 'Физический экземпляр', add: 'Принять в фонд',
    fields: [inventoryField], createFields: [
      { key: 'book', label: 'Книга', type: 'select', source: 'books', required: true }, hallField, inventoryField,
    ],
    columns: [col('inventory_number', 'Инвентарный номер'), col('book_title', 'Книга'), col('hall_name', 'Зал'),
      col('status', 'Статус', row => statuses[row.status] || text(row.status)), col('received_at', 'Поступление')],
    search: row => [row.inventory_number, row.book_title, row.hall_name],
  },
}
