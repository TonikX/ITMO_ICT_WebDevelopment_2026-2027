export const titles = {
  lessons: 'Расписание', grades: 'Ведомость', report: 'Отчёт за четверть', analytics: 'Аналитика',
  classes: 'Классы', students: 'Ученики', teachers: 'Учителя', assignments: 'Учебная нагрузка',
  subjects: 'Предметы', classrooms: 'Кабинеты', 'academic-years': 'Учебные годы', quarters: 'Четверти',
}

export const categories = { basic: 'Базовый', profile: 'Профильный' }
export const statuses = { planned: 'Запланирован', completed: 'Проведён', cancelled: 'Отменён' }
const sex = { male: 'Мальчик', female: 'Девочка' }
const dates = [['start_date', 'Начало', 'date'], ['end_date', 'Окончание', 'date']]
const person = [['last_name', 'Фамилия'], ['first_name', 'Имя']]
const schoolClass = ['school_class', 'Класс', 'classes']
const year = ['academic_year', 'Учебный год', 'academic-years']

export const fields = {
  'academic-years': [['name', 'Название года'], ...dates],
  quarters: [year, ['number', 'Четверть', 'number', 4], ...dates],
  subjects: [['name', 'Предмет']],
  classrooms: [['number', 'Номер кабинета'], ['category', 'Категория', categories]],
  teachers: [...person, ['patronymic', 'Отчество'], ['position', 'Должность'],
    ['qualification', 'Квалификация'], ['assigned_classroom', 'Кабинет', 'classrooms']],
  classes: [['name', 'Название класса'], year, ['homeroom_teacher', 'Классный руководитель', 'teachers']],
  students: [...person, ['sex', 'Пол', sex], schoolClass],
  assignments: [['teacher', 'Учитель', 'teachers'], ['subject', 'Предмет', 'subjects'], schoolClass, ...dates],
  lessons: [['teaching_assignment', 'Учебная нагрузка', 'assignments'], ['date', 'Дата', 'date'],
    ['lesson_number', 'Номер урока', 'number'], ['actual_teacher', 'Кто проводит урок', 'teachers'],
    ['classroom', 'Кабинет', 'classrooms'], ['status', 'Статус', statuses]],
}

export function day(date = new Date(), delta = 0) {
  const d = new Date(date)
  d.setUTCDate(d.getUTCDate() + delta)
  return d.toISOString().slice(0, 10)
}

export function format(date) {
  return date.split('-').reverse().join('.')
}

export function fullName(row) {
  return [row.last_name, row.first_name, row.patronymic].filter(Boolean).join(' ')
}
