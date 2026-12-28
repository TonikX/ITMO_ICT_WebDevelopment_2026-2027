const [search, form, status, list] = ['search', 'form', 'status', 'list'].map(id => document.getElementById(id))
let projects = []

function render() {
  const query = search.value.trim().toLowerCase()
  list.replaceChildren(...projects
    .filter(p => p.name.toLowerCase().includes(query))
    .map(p => Object.assign(document.createElement('li'), { textContent: p.name })))
}

async function load() {
  try {
    const response = await fetch('projects.json')
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    projects = await response.json()
    render()
  } catch (error) {
    status.textContent = `Ошибка загрузки: ${error.message}`
  }
}

search.addEventListener('input', render)
form.addEventListener('submit', event => {
  event.preventDefault()
  const name = form.elements.title.value.trim()
  if (!name) return
  projects.push({ name })
  form.reset()
  render()
})
load()
