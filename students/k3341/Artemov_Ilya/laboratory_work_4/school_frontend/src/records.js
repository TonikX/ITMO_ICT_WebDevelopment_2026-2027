import { optionsFor, recordName, resources, schoolYear, weekdays } from './resources'

const filters = {
  teachers: ['subject'],
  students: ['school_class', 'quarter'],
  classes: ['academic_year'],
  enrollments: ['student', 'school_class', 'quarter'],
  'teaching-assignments': ['teacher', 'subject', 'school_class', 'quarter'],
  lessons: ['school_class', 'quarter', 'teacher', 'weekday'],
  grades: ['student', 'subject', 'school_class', 'quarter'],
  classrooms: ['kind'],
  subjects: [],
  quarters: ['academic_year'],
}

const relations = {
  subject: ['Предмет', 'subjects'], teacher: ['Учитель', 'teachers'],
  student: ['Ученик', 'students'], school_class: ['Класс', 'classes'], quarter: ['Четверть', 'quarters'],
}

export function filterFields(key, data, selected, weekly) {
  const fields = weekly ? ['school_class', 'quarter'] : filters[key]
  return fields.map(name => {
    if (name === 'weekday') return { name, label: 'День недели', items: weekdays }
    if (name === 'kind') return { name, label: 'Тип кабинета', items: resources.classrooms.fields[1].options }
    if (name === 'academic_year') {
      const years = [...new Set(data[key].map(row => row.academic_year))].sort((a, b) => b - a)
      return { name, label: 'Учебный год', items: years.map(value => ({ value, title: schoolYear(value) })) }
    }
    const [label, resource] = relations[name]
    let rows = data[resource]
    if (name === 'quarter' && selected.school_class) {
      const group = data.classes.find(row => row.id === selected.school_class)
      rows = rows.filter(row => row.academic_year === group?.academic_year)
    }
    return { name, label, items: optionsFor(resource, data, rows) }
  })
}

export function lessonDetails(data) {
  const byId = new Map(data['teaching-assignments'].map(row => [row.id, row]))
  return data.lessons.map(row => {
    const assignment = byId.get(row.teaching_assignment)
    return { ...row, school_class: assignment?.school_class, quarter: assignment?.quarter,
      subject: assignment?.subject, teacher: row.actual_teacher ?? assignment?.teacher }
  })
}

export function filteredRecords(key, data, selected, search) {
  const terms = (search || '').trim().toLowerCase().split(/\s+/).filter(Boolean)
  const matches = row => Object.entries(selected).every(([name, value]) => value == null || row[name] === value)
  let rows = data[key]
  if (key === 'students') {
    if (selected.school_class || selected.quarter) {
      const ids = new Set(data.enrollments.filter(matches).map(row => row.student))
      rows = rows.filter(row => ids.has(row.id))
    }
  } else if (key === 'teachers') {
    if (selected.subject) {
      const ids = new Set(data['teaching-assignments'].filter(matches).map(row => row.teacher))
      rows = rows.filter(row => ids.has(row.id))
    }
  } else if (key === 'grades') {
    const assignments = new Map(data['teaching-assignments'].map(row => [row.id, row]))
    const enrollments = new Map(data.enrollments.map(row => [row.id, row]))
    rows = rows.filter(row => matches({ ...enrollments.get(row.enrollment),
      subject: assignments.get(row.teaching_assignment)?.subject }))
  } else {
    rows = (key === 'lessons' ? lessonDetails(data) : rows).filter(matches)
  }
  if (!terms.length) return rows
  return rows.filter(row => {
    const label = resources[key].label?.(row, data) ?? resources[key].fields.map(field =>
      field.resource ? recordName(field.resource, row[field.name], data) : row[field.name]).join(' ')
    const text = label.toLowerCase()
    return terms.every(term => text.includes(term))
  })
}

export function deletionText(key, row, data) {
  const name = resources[key].label?.(row, data)
  switch (key) {
    case 'teachers': return `Удалить учителя «${name}»? Будут сняты классное руководство, закрепление за предметами и замены. Если урок останется без учителя, удаление будет отменено.`
    case 'students': return `Удалить ученика «${name}»? Все его зачисления и оценки будут удалены без возможности восстановления.`
    case 'enrollments': return `Удалить зачисление «${name}»? Вместе с ним удалятся все связанные оценки.`
    case 'lessons': return `Удалить урок «${recordName('teaching-assignments', row.teaching_assignment, data)}» из расписания? ${weekdays[row.weekday - 1].title}, урок №${row.lesson_number}, кабинет ${recordName('classrooms', row.classroom, data)}.`
    case 'teaching-assignments': return `Удалить назначение «${name}»? Удаление возможно, только если нет связанных уроков и оценок.`
    case 'classrooms': return `Удалить кабинет №${name}? Закрепление кабинета за учителями будет снято. Кабинет с уроками удалить нельзя.`
    case 'classes': return `Удалить класс «${name}»? Класс с зачислениями или назначениями удалить нельзя.`
    case 'subjects': return `Удалить предмет «${name}»? Предмет с назначениями удалить нельзя.`
    case 'quarters': return `Удалить период «${name}»? Четверть с зачислениями или назначениями удалить нельзя.`
  }
}
