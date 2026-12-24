export const labels = {
  number:'Номер', name:'Зал', capacity:'Вместимость', current_readers_count:'Читателей',
  cipher:'Шифр', title:'Название', authors:'Авторы', publisher:'Издательство',
  publication_year:'Год издания', section:'Раздел', copies_count:'Экземпляров',
  allocations:'По залам', total_copies:'Всего', reading_room_id:'Зал',
  from_reading_room_id:'Из зала', to_reading_room_id:'В зал',
  ticket_number:'Билет', full_name:'ФИО', passport_number:'Номер паспорта',
  birth_date:'Дата рождения', address:'Адрес', phone:'Телефон', education:'Образование',
  has_academic_degree:'Учёная степень', reading_room:'Зал', reading_room_name:'Зал',
  expulsion_date:'Выписан', reregistration_date:'Перерегистрация',
  book:'Книга', reader:'Читатель', book_title:'Книга', reader_name:'Читатель',
  issue_date:'Выдана', return_date:'Возвращена'
}
export const sections = {
  rooms: ['Читальные залы','Добавить зал','number name capacity current_readers_count','number name capacity'],
  books: ['Книжный фонд','Принять книгу','cipher title authors publication_year section allocations total_copies','cipher title authors publisher publication_year section'],
  readers: ['Читатели','Записать читателя','ticket_number full_name phone reading_room_name reregistration_date expulsion_date','ticket_number full_name passport_number birth_date address phone education has_academic_degree reading_room'],
  loans: ['Выдачи','Выдать книгу','book_title reader_name reading_room issue_date return_date','book reader reading_room']
}
export const actions = {
  books: {
    'transfer-hall':['Переместить','from_reading_room_id to_reading_room_id copies_count'],
    'write-off':['Списать','reading_room_id copies_count'],
    reclassify:['Сменить шифр','cipher section','PATCH']
  },
  readers: {
    'change-hall':['Сменить зал','reading_room_id','PATCH'],
    reregister:['Перерегистрировать','ticket_number'],
    unsubscribe:['Выписать','']
  },
  loans: {'return-book':['Вернуть','']}
}
