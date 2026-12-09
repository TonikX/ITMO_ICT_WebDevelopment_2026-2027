export const races = { s: 'student', d: 'developer', t: 'teamlead' }

export function filterWarriors(warriors, search) {
  const query = search.trim().toLocaleLowerCase('ru')
  return warriors.filter(warrior => warrior.name.toLocaleLowerCase('ru').includes(query))
}

export function parseWarriors(data) {
  if (!Array.isArray(data) || data.some(item => !item || !Number.isSafeInteger(item.id)
    || typeof item.name !== 'string' || !Object.hasOwn(races, item.race))
    || new Set(data.map(item => item.id)).size !== data.length) {
    throw new Error('В файле ожидался список воинов с уникальными идентификаторами')
  }
  return data
}

export function createWarrior(id, name, race) {
  const cleanName = name.trim()
  if (!cleanName || cleanName.length > 120 || !Object.hasOwn(races, race)) {
    throw new Error('Укажите имя до 120 символов и выберите расу')
  }
  return { id, name: cleanName, race }
}
