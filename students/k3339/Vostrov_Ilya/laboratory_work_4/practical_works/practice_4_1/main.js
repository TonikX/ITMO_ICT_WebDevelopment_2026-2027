import '../../src/style.css'
document.querySelector('#app').innerHTML = `<main><h1>Локальный каталог</h1>
<div class="tools"><select id="category"><option value="warriors">Воины</option><option value="books">Книги</option></select>
<input type="search" placeholder="Поиск" id="query"><select id="filter"></select><button id="sort">По алфавиту</button></div>
<div class="panel" id="result"></div><h3>Добавить запись</h3>
<form id="entry"><input required maxlength="120" id="title"><select id="kind"></select><input id="level" type="number" step="1" min="0" required><button>Добавить</button></form></main>`
const field = (id) => document.getElementById(id)
const groups = {
  warriors: ['Студент', 'Разработчик', 'Тимлид'],
  books: ['Поэзия', 'Проза', 'Драма'],
}
let data,
  sorted = false
const category = () => field('category').value
function draw() {
  const query = field('query').value.trim().toLowerCase(),
    filter = field('filter').value
  const matches = data[category()].filter(
    (r) =>
      r.name.toLowerCase().includes(query) && (!filter || r.race === filter),
  )
  // sort меняет массив на месте. filter уже создал отдельный массив.
  if (sorted) matches.sort((a, b) => a.name.localeCompare(b.name, 'ru'))
  const result = field('result')
  result.textContent = matches.length ? '' : 'Ничего не найдено'
  for (const r of matches) {
    const line = document.createElement('p'),
      remove = document.createElement('button')
    line.textContent = [r.name, r.race, r.level].join(' · ') + ' '
    remove.textContent = 'Удалить'
    remove.onclick = () => {
      data[category()] = data[category()].filter((item) => item.id !== r.id)
      draw()
    }
    line.append(remove)
    result.append(line)
  }
}
function select() {
  const books = category() === 'books'
  field('title').placeholder = books ? 'Название' : 'Имя'
  field('level').placeholder = books ? 'Количество' : 'Уровень'
  field('filter').replaceChildren(
    new Option(books ? 'Все жанры' : 'Все расы', ''),
  )
  field('kind').replaceChildren()
  for (const value of groups[category()])
    for (const id of ['filter', 'kind']) field(id).add(new Option(value, value))
  field('query').value = ''
  field('entry').reset()
  draw()
}
async function load() {
  const response = await fetch(new URL('./data.json', import.meta.url))
  if (!response.ok) throw Error('Ошибка загрузки')
  data = await response.json()
  for (const key in groups)
    if (
      !Array.isArray(data[key]) ||
      !data[key].every(
        (r) =>
          Number.isInteger(r.id) &&
          typeof r.name === 'string' &&
          r.name.trim() &&
          groups[key].includes(r.race) &&
          Number.isInteger(r.level) &&
          r.level >= 0,
      )
    )
      throw Error('Ошибка в данных каталога')
  select()
  field('category').onchange = select
  field('query').oninput = field('filter').onchange = draw
  field('sort').onclick = () => {
    sorted = !sorted
    field('sort').textContent = sorted ? 'Исходный порядок' : 'По алфавиту'
    draw()
  }
  field('entry').onsubmit = (e) => {
    e.preventDefault()
    const rows = data[category()],
      name = field('title').value.trim(),
      level = field('level').valueAsNumber
    if (!name || !Number.isInteger(level) || level < 0) return
    rows.push({
      id: Math.max(0, ...rows.map((r) => r.id)) + 1,
      name,
      race: field('kind').value,
      level,
    })
    e.target.reset()
    draw()
  }
}
load().catch((e) => (field('result').textContent = e.message))
