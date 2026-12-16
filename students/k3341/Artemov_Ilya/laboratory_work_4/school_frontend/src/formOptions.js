import { lessonDetails } from './records'
import { optionsFor, resources } from './resources'

export function assignmentLocked(key, row, data) {
  return key === 'teaching-assignments' && row &&
    [...data.grades, ...data.lessons].some(item => item.teaching_assignment === row.id)
}

export function lessonSlot(data, form, selected) {
  const assignment = data['teaching-assignments'].find(row => row.id === form.teaching_assignment)
  if (!assignment || !form.weekday || !Number(form.lesson_number)) return null
  const concurrent = lessonDetails(data).filter(row => row.id !== selected?.id &&
    row.quarter === assignment.quarter && row.weekday === form.weekday &&
    row.lesson_number === Number(form.lesson_number))
  return {
    classBusy: concurrent.some(row => row.school_class === assignment.school_class),
    teachers: new Set(concurrent.map(row => row.teacher)),
    rooms: new Set(concurrent.map(row => row.classroom)),
    regular: assignment.teacher,
  }
}

export function slotProblem(slot, form, data) {
  if (!slot) return ''
  if (slot.classBusy) return 'У класса уже есть урок в это время. Измените день или номер урока.'
  if (slot.rooms.size >= data.classrooms.length) return 'Нет свободных кабинетов. Проверьте раздел «Кабинеты» или выберите другое время.'
  const teacher = form.actual_teacher ?? slot.regular
  if (!teacher) return 'Нет закреплённого учителя. Укажите замену или измените назначение.'
  if (slot.teachers.has(teacher)) return 'Учитель уже ведёт урок в это время. Выберите замену или другое время.'
  return ''
}

export function fieldOptions(key, field, data, form, selected, slot) {
  const name = field.name
  if (key === 'quarters' && name === 'number') {
    return field.options.filter(option => !data.quarters.some(row => row.id !== selected?.id &&
      row.academic_year === Number(form.academic_year) && row.number === option.value))
  }
  if (!field.resource) return field.options
  let rows = data[field.resource]
  if (name === 'quarter' && form.school_class) {
    const group = data.classes.find(row => row.id === form.school_class)
    rows = rows.filter(row => row.academic_year === group?.academic_year)
  }
  if (key === 'enrollments' && name === 'student' && form.quarter) {
    const used = new Set(data.enrollments.filter(row => row.id !== selected?.id && row.quarter === form.quarter)
      .map(row => row.student))
    rows = rows.filter(row => !used.has(row.id))
  }
  if (key === 'teaching-assignments' && name === 'subject') {
    const used = new Set(data[key].filter(row => row.id !== selected?.id &&
      row.school_class === form.school_class && row.quarter === form.quarter).map(row => row.subject))
    rows = rows.filter(row => !used.has(row.id))
  }
  if (key === 'teaching-assignments' && name === 'teacher' && selected) {
    const lessons = lessonDetails(data)
    const regular = lessons.filter(row => row.teaching_assignment === selected.id && !row.actual_teacher)
    const busy = new Set(lessons.filter(row => row.teaching_assignment !== selected.id &&
      row.quarter === form.quarter && regular.some(item =>
        item.weekday === row.weekday && item.lesson_number === row.lesson_number)).map(row => row.teacher))
    rows = rows.filter(row => !busy.has(row.id))
  }
  if (slot && name === 'classroom') rows = rows.filter(row => !slot.rooms.has(row.id))
  if (slot && name === 'actual_teacher') rows = rows.filter(row => !slot.teachers.has(row.id))
  return optionsFor(field.resource, data, rows)
}

export function orderedFields(key) {
  const order = {
    enrollments: ['school_class', 'quarter', 'student'],
    'teaching-assignments': ['school_class', 'quarter', 'subject', 'teacher'],
  }[key]
  const fields = resources[key].fields
  return order ? order.map(name => fields.find(field => field.name === name)) : fields
}
