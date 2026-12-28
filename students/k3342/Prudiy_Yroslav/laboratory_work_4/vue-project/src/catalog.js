export const education = { primary:'Начальное', secondary:'Среднее', higher:'Высшее', academic_degree:'Учёная степень' }
export const fullName = r => [r.last_name,r.first_name,r.middle_name].filter(Boolean).join(' ')
export const date = value => value ? new Date(value).toLocaleDateString('ru-RU') : '—'
export const endings = { lost:'Утеря', returned:'Возврат', written_off:'Списание' }
export const sections = {
  books: { add:'Добавить книгу', load:['books','authors','halls'],
    columns:{ title:'Название', by:'Авторы', publication_year:'Год', section:'Раздел', cipher:'Шифр' },
    fields:['title','authors','publisher','publication_year','section','cipher'] },
  authors: { add:'Добавить автора', load:['authors'], columns:{ full_name:'ФИО автора' }, fields:['full_name'] },
  copies: { add:'Принять в фонд', load:['books','halls','copies','loans'],
    columns:{ inventory_number:'Инв. номер', bookName:'Издание', hallName:'Зал', received:'Поступление', status:'Состояние', write_off_reason:'Причина' },
    fields:['book','inventory_number','hall'] },
  readers: { add:'Записать читателя', load:['readers','halls','readers/expired'],
    columns:{ ticket_number:'Билет', person:'Читатель', phone:'Телефон', hallName:'Зал', renewal:'Регистрация', status:'Статус' },
    fields:['ticket_number','last_name','first_name','middle_name','passport','birth_date','phone','address','education','academic_degree','hall'] },
  halls: { add:'Добавить зал', load:['halls','copies','readers'],
    columns:{ hall_number:'Номер', name:'Зал', capacity:'Мест', stock:'Экземпляров', members:'Читателей' },
    fields:['hall_number','name','capacity'] },
  loans: { add:'Выдать книгу', load:['loans','books','readers','copies'],
    columns:{ bookName:'Книга', number:'Инв. номер', person:'Читатель', issued:'Выдача', status:'Состояние', closed:'Закрытие' },
    fields:['reader','copy'] }
}
export const labels = {
  title:'Название', authors:'Авторы', publisher:'Издательство', publication_year:'Год издания', section:'Раздел', cipher:'Шифр',
  full_name:'ФИО автора', book:'Издание', inventory_number:'Инвентарный номер', hall:'Читальный зал', ticket_number:'Номер билета',
  last_name:'Фамилия', first_name:'Имя', middle_name:'Отчество', passport:'Паспорт', birth_date:'Дата рождения', phone:'Телефон',
  address:'Адрес', education:'Образование', academic_degree:'Учёная степень', hall_number:'Номер зала', name:'Название зала',
  capacity:'Вместимость', reader:'Читатель', copy:'Свободный экземпляр', reason:'Причина списания'
}
export const actions = {
  edit:['Редактировать'], remove:['Удалить',[],'Запись будет удалена из каталога.'],
  transfer:['Перевести в другой зал',['hall']], reregister:['Перерегистрировать',['ticket_number']],
  exclude:['Выписать',[],'Действующая регистрация читателя будет закрыта.'],
  'write-off':['Списать',['reason'],'Экземпляр покинет фонд. Открытая выдача будет закрыта.'],
  return:['Оформить возврат',[],'Подтвердите получение экземпляра от читателя.'],
  lost:['Отметить утерю',[],'Выдача будет закрыта, экземпляр будет списан.']
}

export function formatData(data) {
  const index = key => Object.fromEntries((data[key] || []).map(x=>[x.id,x]))
  const books=index('books'), authors=index('authors'), halls=index('halls'), readers=index('readers'), copies=index('copies')
  const issued = new Set(data.loans?.filter(x=>!x.closed_at).map(x=>x.copy))
  const expired = new Set(data['readers/expired']?.map(x=>x.id))
  const hallName = id => halls[id] ? halls[id].hall_number+' · '+halls[id].name : '—'
  const bookName = id => books[id] ? books[id].title+' · '+books[id].cipher : '—'
  const person = r => fullName(r)+' · '+r.ticket_number
  const options = (list, title) => list?.map(x=>({ value:x.id, title:title(x) })) || []
  const choices = {
    authors:options(data.authors,a=>a.full_name), book:options(data.books,b=>bookName(b.id)),
    hall:options(data.halls,h=>hallName(h.id)), reader:options(data.readers?.filter(r=>!r.excluded_at),person),
    copy:options(data.copies?.filter(c=>!c.written_off_at && !issued.has(c.id)),c=>c.inventory_number+' · '+bookName(c.book)),
    education:Object.entries(education).filter(([k])=>k!=='academic_degree').map(([value,title])=>({value,title}))
  }
  const rows = {
    authors:data.authors,
    books:data.books?.map(b=>({...b,by:b.authors.map(id=>authors[id]?.full_name).join(', ')})),
    halls:data.halls?.map(h=>({...h,stock:data.copies?.filter(c=>c.hall===h.id).length,
      members:data.readers?.filter(r=>r.hall===h.id).length})),
    copies:data.copies?.map(c=>({...c,bookName:bookName(c.book),hallName:hallName(c.hall),received:date(c.acquired_at),
      status:c.written_off_at?'Списан':issued.has(c.id)?'На руках':'Доступен'})),
    readers:data.readers?.map(r=>({...r,person:fullName(r),hallName:hallName(r.hall),renewal:date(r.last_reregistered_at||r.registered_at),
      status:r.excluded_at?'Выписан':expired.has(r.id)?'Более года':'Активен'})),
    loans:data.loans?.map(l=>({...l,bookName:bookName(copies[l.copy]?.book),number:copies[l.copy]?.inventory_number,
      person:readers[l.reader]?person(readers[l.reader]):'—',issued:date(l.issued_at),closed:date(l.closed_at),status:endings[l.close_reason]||'На руках'})).reverse()
  }
  return { rows, choices, hallName }
}
