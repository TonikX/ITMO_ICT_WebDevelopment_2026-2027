const races = { s: 'Студент', d: 'Разработчик', t: 'Руководитель' }
const form = document.querySelector('form')
const query = document.querySelector('#search')
const field = document.querySelector('#name')
const race = document.querySelector('#race')
const loadButton = document.querySelector('#load')
const message = document.querySelector('[role=alert]')
const body = document.querySelector('tbody')
let warriors = []

function render() {
  const part = query.value.trim().toLowerCase()
  const rows = warriors.filter(person => person.name.toLowerCase().includes(part))
  body.replaceChildren()
  for (const person of rows) {
    const row = body.insertRow()
    row.insertCell().textContent = person.name
    row.insertCell().textContent = races[person.race]
  }
  document.querySelector('#count').textContent =
    'Показано: ' + rows.length + ' из ' + warriors.length + (rows.length ? '' : '. Ничего не найдено')
}

function valid(person) {
  return person && Number.isInteger(person.id) && typeof person.name === 'string'
    && person.name.trim() && Object.hasOwn(races, person.race)
}

async function load() {
  const controls = [loadButton, ...form.elements]
  controls.forEach(control => { control.disabled = true })
  message.textContent = ''
  try {
    const response = await fetch('./warriors.json', { cache: 'no-store' })
    if (!response.ok) throw new Error('HTTP ' + response.status)
    const data = await response.json()
    if (!Array.isArray(data) || !data.every(valid)) throw new Error('Неверная структура ответа')
    warriors = data
    render()
  } catch (error) {
    message.textContent = error instanceof SyntaxError ? 'Ошибка разбора JSON' : error.message
  } finally {
    controls.forEach(control => { control.disabled = false })
  }
}

form.addEventListener('submit', event => {
  event.preventDefault()
  const name = field.value.trim()
  if (!name || !race.value) {
    message.textContent = 'Укажите имя и выберите расу.'
    return
  }
  message.textContent = ''
  const id = Math.max(0, ...warriors.map(person => person.id)) + 1
  warriors.push({ id, name, race: race.value })
  form.reset()
  render()
})
query.addEventListener('input', render)
loadButton.addEventListener('click', load)
load()
