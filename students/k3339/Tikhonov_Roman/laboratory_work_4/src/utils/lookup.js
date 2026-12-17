export function nameById(list, id, key = 'name') {
  const entry = list.find((item) => item.id === id)
  return entry ? entry[key] : id
}

export function fullNameOf(item) {
  return [item.last_name, item.first_name, item.middle_name].filter(Boolean).join(' ')
}

export function vacancyTitleOf(vacancy, professions, employers) {
  return nameById(professions, vacancy.profession) + ' (' + nameById(employers, vacancy.employer) + ')'
}
