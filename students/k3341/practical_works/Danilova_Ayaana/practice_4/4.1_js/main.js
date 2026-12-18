const listEl = document.getElementById('warrior-list')
const searchEl = document.getElementById('search')
const statusEl = document.getElementById('status')
const form = document.getElementById('warrior-form')
let warriors = []
let nextId = 1

function renderList() {
  const query = searchEl.value.trim().toLocaleLowerCase('ru')
  const visible = warriors.filter(w => w.name.toLocaleLowerCase('ru').includes(query))
  listEl.replaceChildren()
  for (const warrior of visible) {
    const item = document.createElement('li')
    item.textContent = `${warrior.name} — раса ${warrior.race}, уровень ${warrior.level}`
    listEl.append(item)
  }
  statusEl.textContent = visible.length ? `Показано: ${visible.length} из ${warriors.length}` : 'Ничего не найдено'
}

async function loadFromJson() {
  try {
    const response = await fetch('./warriors.json', { cache: 'no-store' })
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    const data = await response.json()
    if (!Array.isArray(data) || !data.every(w => Number.isSafeInteger(w.id) && w.id > 0 && typeof w.name === 'string' && w.name.trim() && ['s', 'd', 't'].includes(w.race) && Number.isSafeInteger(w.level) && w.level >= 1)) throw new Error('Неверная структура JSON')
    warriors = data
    nextId = Math.max(0, ...data.map(w => w.id)) + 1
    renderList()
  } catch (error) {
    statusEl.textContent = `Ошибка загрузки: ${error.message}`
  }
}

searchEl.addEventListener('input', renderList)
document.getElementById('load-json').addEventListener('click', loadFromJson)
form.addEventListener('submit', event => {
  event.preventDefault()
  const name = document.getElementById('warrior-name').value.trim()
  const race = document.getElementById('warrior-race').value
  const level = Number(document.getElementById('warrior-level').value)
  if (!name || !['s', 'd', 't'].includes(race) || !Number.isSafeInteger(level) || level < 1) {
    statusEl.textContent = 'Проверьте имя, расу и целый положительный уровень'
    return
  }
  warriors.push({ id: nextId++, name, race, level })
  form.reset()
  renderList()
})

loadFromJson()
