export const personFields = [
  { key: 'last_name', label: 'Фамилия', required: true, maxlength: 50 },
  { key: 'first_name', label: 'Имя', required: true, maxlength: 50 },
  { key: 'middle_name', label: 'Отчество', maxlength: 50 },
  { key: 'birth_date', label: 'Дата рождения', type: 'date', required: true },
]

export const agentFields = [
  ...personFields.slice(0, 3),
  { key: 'passport_series', label: 'Серия паспорта', required: true, maxlength: 10 },
  { key: 'passport_number', label: 'Номер паспорта', required: true, maxlength: 10 },
  { key: 'phone', label: 'Телефон', maxlength: 20 },
  { key: 'email', label: 'Почта', type: 'email', maxlength: 100 },
]

export const organizationFields = [
  { key: 'code', label: 'Код организации', required: true, maxlength: 20 },
  { key: 'full_name', label: 'Полное наименование', required: true, maxlength: 200 },
  { key: 'short_name', label: 'Краткое наименование', maxlength: 100 },
  { key: 'address', label: 'Адрес', maxlength: 200 },
  { key: 'bank_number', label: 'Банковский счет', maxlength: 20 },
  { key: 'specialization', label: 'Специализация', maxlength: 50 },
]

export const contractTypes = [
  { title: 'Коллективный', value: 'collective' },
  { title: 'Индивидуальный', value: 'individual' },
]

export const decisions = [
  { title: 'На рассмотрении', value: 'pending' },
  { title: 'Выплачено', value: 'paid' },
  { title: 'Отказано', value: 'denied' },
]
