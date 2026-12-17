/** '2026-11-30' → '30.11.2026' */
export function formatDate(value) {
  if (!value) return '—'
  const [y, m, d] = String(value).slice(0, 10).split('-')
  return d && m && y ? `${d}.${m}.${y}` : value
}

/** Сегодняшняя дата в формате YYYY-MM-DD (по местному времени) */
export function today() {
  const now = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`
}

export const EDUCATION = [
  { value: 'primary', title: 'Начальное' },
  { value: 'secondary', title: 'Среднее' },
  { value: 'higher', title: 'Высшее' },
]

export const WRITE_OFF_REASONS = [
  { value: 'old', title: 'Ветхий' },
  { value: 'lost', title: 'Утерян' },
]

export const MONTHS = [
  'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
  'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь',
].map((title, i) => ({ title, value: i + 1 }))

export function titleOf(list, value) {
  return list.find((item) => item.value === value)?.title || value || '—'
}
