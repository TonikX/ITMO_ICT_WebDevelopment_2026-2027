const moscowDate = new Intl.DateTimeFormat('sv-SE', {
  timeZone: 'Europe/Moscow',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
})

const rubles = new Intl.NumberFormat('ru-RU', {
  style: 'currency',
  currency: 'RUB',
})

export function todayInMoscow() {
  return moscowDate.format(new Date())
}

export function fullName(driver) {
  let name = `${driver.last_name} ${driver.first_name}`
  if (driver.middle_name) {
    name += ` ${driver.middle_name}`
  }
  return name
}

export function driverClassName(classes, id) {
  for (const driverClass of classes) {
    if (driverClass.class_id === id) {
      return driverClass.class_name
    }
  }
  return '-'
}

export function employmentStatus(driver, today) {
  if (driver.employment_date > today) {
    return { value: 'pending', label: 'Ещё не трудоустроен', color: 'muted' }
  }
  if (driver.dismissal_date && driver.dismissal_date < today) {
    return { value: 'dismissed', label: 'Уволен', color: 'muted' }
  }
  return { value: 'working', label: 'Работает', color: 'success' }
}

export function displayDate(date) {
  if (!date) {
    return '-'
  }
  const [year, month, day] = date.split('-')
  return `${day}.${month}.${year}`
}

export function displaySalary(salary) {
  if (salary === null) {
    return 'Тариф не найден'
  }
  return rubles.format(Number(salary))
}
