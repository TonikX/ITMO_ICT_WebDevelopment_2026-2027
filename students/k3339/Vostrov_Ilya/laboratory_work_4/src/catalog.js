export const sections = {
  loans: ['Выдачи', 'Выдать книгу', 'loan_id', ['reader', 'book', 'hall']],
  readers: [
    'Читатели',
    'Добавить читателя',
    'reader_id',
    [
      'card_number',
      'full_name',
      'passport_number',
      'birth_date',
      'address',
      'phone',
      'education',
      'has_degree',
      'hall_id',
    ],
  ],
  books: [
    'Каталог',
    'Добавить книгу',
    'book_id',
    ['book_cipher', 'title', 'publisher', 'publication_year', 'section'],
  ],
  authors: ['Авторы', 'Добавить автора', 'author_id', ['full_name']],
  halls: [
    'Читальные залы',
    'Добавить зал',
    'hall_id',
    ['hall_number', 'hall_name', 'capacity'],
  ],
  movements: [
    'Движение фонда',
    'Оформить движение',
    'movement_id',
    [
      'event_type',
      'book',
      'from_hall',
      'to_hall',
      'quantity',
      'writeoff_reason',
    ],
  ],
  link: ['', 'Добавить автора книги', 'id', ['author', 'author_order']],
  confirm: ['', 'Подтвердить регистрацию', '', ['card_number']],
  transfer: ['', 'Перевести читателя', '', ['hall_id']],
  register: ['', 'Записать в зал', '', ['hall_id']],
}
export const names = {
  reader: 'Читатель',
  book: 'Книга',
  hall: 'Зал',
  card_number: 'Номер билета',
  full_name: 'ФИО',
  passport_number: 'Паспорт',
  birth_date: 'Дата рождения',
  address: 'Адрес',
  phone: 'Телефон',
  education: 'Образование',
  has_degree: 'Учёная степень',
  hall_id: 'Зал',
  book_cipher: 'Шифр',
  title: 'Название',
  publisher: 'Издательство',
  publication_year: 'Год издания',
  section: 'Раздел',
  hall_number: 'Номер',
  hall_name: 'Название зала',
  capacity: 'Вместимость',
  event_type: 'Операция',
  from_hall: 'Из зала',
  to_hall: 'В зал',
  quantity: 'Количество',
  writeoff_reason: 'Причина списания',
  author: 'Автор',
  author_order: 'Порядок публикации',
}
export const education = {
  primary: 'Начальное',
  secondary: 'Среднее',
  higher: 'Высшее',
  degree: 'Учёная степень',
}
export const types = {
  receive: 'Поступление',
  transfer: 'Перевод',
  writeoff: 'Списание',
}
export const date = (value) =>
  value
    ? new Date(value).toLocaleDateString('ru-RU', { timeZone: 'Europe/Moscow' })
    : '—'
export const current = (r) => r?.periods.find((p) => !p.end_at)?.hall
export const authors = (b) =>
  b.authors.map((a) => a.author_info.full_name).join(', ')
