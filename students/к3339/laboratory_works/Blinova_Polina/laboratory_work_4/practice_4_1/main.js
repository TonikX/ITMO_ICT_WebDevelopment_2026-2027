import { createWarrior, filterWarriors, parseWarriors, races } from './warriors.js'

const list = document.querySelector('#warriors')
const search = document.querySelector('#search')
const count = document.querySelector('#count')
const status = document.querySelector('#status')
const error = document.querySelector('#error')
const reload = document.querySelector('#reload')
const form = document.querySelector('#warrior-form')
const fields = document.querySelector('#form-fields')
const nameInput = document.querySelector('#name')
const raceInput = document.querySelector('#race')

let warriors = []
let nextId = 1
let loaded = false

function renderWarriors() {
  const visible = filterWarriors(warriors, search.value)
  list.replaceChildren()
  for (const warrior of visible) {
    const item = document.createElement('li')
    item.textContent = warrior.name + ' — ' + races[warrior.race]
    list.append(item)
  }
  count.textContent = 'Показано ' + visible.length + ' из ' + warriors.length
}

async function loadWarriors() {
  reload.disabled = true
  fields.disabled = true
  status.textContent = 'Загрузка…'
  error.textContent = ''
  try {
    const response = await fetch('./warriors.json', { cache: 'no-store' })
    if (!response.ok) throw new Error('HTTP ' + response.status)
    warriors = parseWarriors(await response.json())
    nextId = warriors.reduce((next, warrior) => Math.max(next, warrior.id + 1), 1)
    loaded = true
    renderWarriors()
    status.textContent = 'Исходный список загружен'
  } catch (problem) {
    status.textContent = ''
    error.textContent = 'Не удалось загрузить список. ' + problem.message
  } finally {
    reload.disabled = false
    fields.disabled = !loaded
  }
}

search.addEventListener('input', renderWarriors)
reload.addEventListener('click', loadWarriors)
form.addEventListener('submit', event => {
  event.preventDefault()
  if (fields.disabled) return
  error.textContent = ''
  try {
    const warrior = createWarrior(nextId, nameInput.value, raceInput.value)
    nextId += 1
    warriors.push(warrior)
    form.reset()
    search.value = ''
    renderWarriors()
    status.textContent = 'Воин добавлен'
  } catch (problem) {
    error.textContent = problem.message
  }
})

loadWarriors()
