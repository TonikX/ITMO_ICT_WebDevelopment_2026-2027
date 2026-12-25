import { computed } from 'vue'
import { db, termId } from './api'
export const term = computed(() => db.terms?.find((t) => t.id === termId.value))
export const courses = computed(() => term.value?.assignments.filter(a => a.teacher) || [])
export const roster = computed(() => db.enrollments.filter((e) => e.term === termId.value))
export function name(key, id) {
  return label(db[key].find(r => r.id === id))
}
function label(row) {
  if (!row) return '—'
  if (row.last_name) return row.last_name + ' ' + row.first_name
  return row.name || row.number || row.code
}
export const options = (key) => (db[key] || []).map(row => [row.id, label(row)])
export const range = (n) => Array.from({ length: n }, (_, i) => [i + 1, String(i + 1)])
