<script setup>
import { computed, ref, watch } from 'vue'
import { sorted, text } from '../library.js'

const props = defineProps({
  rows: { type: Array, required: true },
  columns: { type: Array, required: true },
  action: String,
  empty: { type: String, default: 'Записей пока нет.' },
})
defineEmits(['select'])
const column = ref('')
const direction = ref(1)
const page = ref(1)
const pageSize = 25
const collator = new Intl.Collator('ru', { numeric: true, sensitivity: 'base' })
const value = (row, col) => col.display ? col.display(row) : row[col.key]
function sortValue(row, col) {
  return row[col.key] ?? value(row, col)
}
const ordered = computed(() => {
  const col = props.columns.find(candidate => candidate.key === column.value)
  return col ? sorted(props.rows, (a, b) => collator.compare(String(sortValue(a, col) ?? ''), String(sortValue(b, col) ?? '')), direction.value) : props.rows
})
const pages = computed(() => Math.max(1, Math.ceil(ordered.value.length / pageSize)))
const visible = computed(() => ordered.value.slice((page.value - 1) * pageSize, page.value * pageSize))
watch(() => props.rows, () => { if (page.value > pages.value) page.value = 1 })

function sortBy(key) {
  direction.value = column.value === key ? -direction.value : 1
  column.value = key
  page.value = 1
}
</script>

<template>
  <p v-if="!rows.length">{{ empty }}</p>
  <template v-else>
    <div class="table-wrap">
      <table>
        <thead><tr>
          <th v-for="col in columns" :key="col.key" scope="col" :aria-sort="column === col.key ? (direction === 1 ? 'ascending' : 'descending') : undefined">
            <button type="button" @click="sortBy(col.key)">{{ col.label }}<span v-if="column === col.key" aria-hidden="true">{{ direction === 1 ? ' ↑' : ' ↓' }}</span></button>
          </th>
          <th v-if="action" scope="col">Действие</th>
        </tr></thead>
        <tbody>
          <tr v-for="(row, index) in visible" :key="row.id ?? row.hall_id ?? row.date ?? index">
            <td v-for="col in columns" :key="col.key">{{ text(value(row, col)) }}</td>
            <td v-if="action"><v-btn size="small" variant="tonal" @click="$emit('select', row)">{{ action }}</v-btn></td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-if="pages > 1" class="toolbar">
      <v-btn variant="text" size="small" :disabled="page === 1" @click="page -= 1">Назад</v-btn>
      <span>Страница {{ page }} из {{ pages }}</span>
      <v-btn variant="text" size="small" :disabled="page === pages" @click="page += 1">Далее</v-btn>
    </div>
  </template>
</template>
