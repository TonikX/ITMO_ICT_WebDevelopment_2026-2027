import { request } from './api'

const days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
export const weekdays = days.map((title, index) => ({ title, value: index + 1 }))

function text(name, label, maxlength, optional = false) {
  return { name, label, maxlength, optional }
}

function number(name, label, min) {
  return { name, label, type: 'number', min }
}

function relation(name, label, resource, optional = false) {
  return { name, label, resource, optional }
}

function choices(name, label, options) {
  return { name, label, options: options.map(([value, title]) => ({ value, title })) }
}

export const resources = {
  teachers: {
    title: 'Учителя',
    fields: [
      text('last_name', 'Фамилия', 100),
      text('first_name', 'Имя', 100),
      text('patronymic', 'Отчество', 100, true),
      text('qualification', 'Квалификация', 100, true),
      text('role', 'Должность', 100, true),
      relation('assigned_classroom', 'Закреплённый кабинет', 'classrooms', true),
    ],
    label: personLabel,
  },
  students: {
    title: 'Ученики',
    fields: [
      text('last_name', 'Фамилия', 100),
      text('first_name', 'Имя', 100),
      choices('sex', 'Пол', [['m', 'Мальчик'], ['f', 'Девочка']]),
    ],
    label: personLabel,
  },
  classes: {
    title: 'Классы',
    fields: [
      text('label', 'Обозначение', 8),
      number('academic_year', 'Год начала учебного года', 1),
      relation('class_teacher', 'Классный руководитель', 'teachers', true),
    ],
    label: row => `${row.label} · ${schoolYear(row.academic_year)}`,
  },
  enrollments: {
    title: 'Зачисления',
    fields: [
      relation('student', 'Ученик', 'students'),
      relation('school_class', 'Класс', 'classes'),
      relation('quarter', 'Четверть', 'quarters'),
    ],
    label: (row, data) => [
      recordName('students', row.student, data),
      recordName('classes', row.school_class, data),
      quarterName(data.quarters.find(quarter => quarter.id === row.quarter)),
    ].join(' · '),
  },
  'teaching-assignments': {
    title: 'Назначения',
    fields: [
      relation('school_class', 'Класс', 'classes'),
      relation('subject', 'Предмет', 'subjects'),
      relation('quarter', 'Четверть', 'quarters'),
      relation('teacher', 'Учитель', 'teachers', true),
    ],
    label: (row, data) => [
      recordName('classes', row.school_class, data),
      recordName('subjects', row.subject, data),
      quarterName(data.quarters.find(quarter => quarter.id === row.quarter)),
    ].join(' · '),
  },
  lessons: {
    title: 'Расписание',
    fields: [
      relation('teaching_assignment', 'Назначение на предмет', 'teaching-assignments'),
      { name: 'weekday', label: 'День недели', options: weekdays },
      number('lesson_number', 'Номер урока', 1),
      relation('classroom', 'Кабинет', 'classrooms'),
      relation('actual_teacher', 'Замена', 'teachers', true),
    ],
  },
  grades: {
    title: 'Оценки',
    fields: [
      relation('enrollment', 'Зачисление ученика', 'enrollments'),
      relation('teaching_assignment', 'Назначение на предмет', 'teaching-assignments'),
      { name: 'value', label: 'Оценка', options: [2, 3, 4, 5].map(value => ({ value, title: String(value) })) },
    ],
  },
  classrooms: {
    title: 'Кабинеты',
    fields: [
      text('number', 'Номер кабинета', 16),
      choices('kind', 'Тип кабинета', [['basic', 'Для базовых дисциплин'], ['profile', 'Для профильных дисциплин']]),
    ],
    label: row => row.number,
  },
  subjects: {
    title: 'Предметы',
    fields: [text('name', 'Название', 120)],
    label: row => row.name,
  },
  quarters: {
    title: 'Четверти',
    fields: [
      number('academic_year', 'Год начала учебного года', 1),
      { name: 'number', label: 'Номер четверти', options: [1, 2, 3, 4].map(value => ({ value, title: String(value) })) },
      { name: 'starts_on', label: 'Начало', type: 'date' },
      { name: 'ends_on', label: 'Окончание', type: 'date' },
    ],
    label: row => `${schoolYear(row.academic_year)} · ${quarterName(row)}`,
  },
}

export function personName(person) {
  return person ? [person.last_name, person.first_name, person.patronymic].filter(Boolean).join(' ') : '—'
}

export function personLabel(person) {
  return person ? `${personName(person)} №${person.id}` : '—'
}

export function schoolYear(year) {
  return `${year}/${year + 1}`
}

function quarterName(quarter) {
  return quarter ? `четв. ${quarter.number}` : '—'
}

export function recordName(key, id, collections) {
  if (id == null) return '—'
  const row = collections[key]?.find(record => record.id === id)
  return row ? resources[key].label(row, collections) : `#${id}`
}

export function optionsFor(key, collections, rows = collections[key] ?? []) {
  return rows.map(row => ({ title: resources[key].label(row, collections), value: row.id }))
}

export async function loadCollections(keys) {
  const values = await Promise.all(keys.map(key => request(`/api/${key}/`)))
  return Object.fromEntries(keys.map((key, index) => [key, values[index]]))
}

export function relatedCollections(key) {
  const keys = new Set([key])
  for (const resource of keys) {
    for (const field of resources[resource].fields) {
      if (field.resource) keys.add(field.resource)
    }
  }
  const dependencies = {
    teachers: ['teaching-assignments', 'subjects'],
    students: ['enrollments', 'classes', 'quarters'],
    enrollments: ['grades'],
    'teaching-assignments': ['lessons', 'grades'],
  }
  for (const extra of dependencies[key] ?? []) keys.add(extra)
  return [...keys]
}

export function assignmentsFor(enrollment, assignments) {
  return assignments.filter(row =>
    row.school_class === enrollment.school_class && row.quarter === enrollment.quarter)
}
