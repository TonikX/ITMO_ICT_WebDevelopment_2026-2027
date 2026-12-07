<script setup>
import { computed, ref } from 'vue'
import { Plus } from '@lucide/vue'
import { api } from '../api.js'
import { columns, displayName, labels, names, relations } from '../resources.js'
import { useLoad } from '../useLoad.js'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'
import RecordDialog from '../components/RecordDialog.vue'
import ActionDialog from '../components/ActionDialog.vue'

const props = defineProps({ resource: String })
const resources = {
  species: columns.species,
  'habitat-zones': ['name', 'continent', 'country'],
  departments: ['name'],
  buildings: ['name', 'department', 'season'],
  enclosures: columns.enclosures,
  employees: columns.employees,
  diets: ['number', 'name', 'diet_type', 'contents'],
  zoos: ['name', 'address', 'is_local'],
}
const current = Object.hasOwn(resources, props.resource) ? props.resource : 'species'
const fields = resources[current]
const editor = ref(null)
const deleting = ref(null)
const { data, loading, error, reload } = useLoad(async () => {
  const related = [...new Set(fields.map(key => relations[key]).filter(Boolean))]
  const [rows, ...lookupRows] = await Promise.all([current, ...related].map(path => api(path + '/')))
  const lookups = Object.fromEntries(related.map((path, index) => [
    path, new Map(lookupRows[index].map(row => [row.id, displayName(row)])),
  ]))
  return { rows, lookups }
})

const meanings = {
  animal_class: { bird: 'Птицы', reptile: 'Рептилии', mammal: 'Млекопитающие', amphibian: 'Земноводные', fish: 'Рыбы', other: 'Прочие' },
  role: { keeper: 'Смотритель', vet: 'Ветеринар' },
  season: { winter: 'Зимний', summer: 'Летний' },
  diet_type: { standard: 'Обычный', junior: 'Детский', diet: 'Диетический', enriched: 'Усиленный' },
}
function valueOf(row, key) {
  const value = row[key]
  if (relations[key]) return data.value.lookups[relations[key]].get(value) ?? '—'
  if (typeof value === 'boolean') return value ? 'Да' : 'Нет'
  return meanings[key]?.[value] ?? (value || '—')
}
const tableColumns = computed(() => [
  ...fields.map(key => ({ key, label: labels[key], format: row => valueOf(row, key) })),
  { key: 'actions', label: 'Действия' },
])

function refresh() {
  editor.value = null
  deleting.value = null
  reload()
}
</script>

<template>
  <div class="page-heading"><div><h1>Справочники</h1><p>Данные для карточек животных, размещения и договоров</p></div></div>
  <nav class="tabs" aria-label="Справочники зоопарка">
    <RouterLink v-for="(_, key) in resources" :key="key" :to="'/catalog/' + key"
      :class="{ active: current === key }" :aria-current="current === key ? 'page' : undefined">{{ names[key] }}</RouterLink>
  </nav>

  <LoadState :loading="loading" :error="error" @retry="reload" />
  <section class="panel">
    <div class="panel-title">
      <h2>{{ names[current] }}</h2>
      <v-btn color="primary" @click="editor = {}"><Plus :size="18" class="button-icon" aria-hidden="true" /> Добавить запись</v-btn>
    </div>
    <DataTable v-if="data" :columns="tableColumns" :rows="data.rows">
      <template #actions="{ row }">
        <div class="row-actions">
          <v-btn variant="text" size="small" @click="editor = { row }">Изменить</v-btn>
          <v-btn variant="text" size="small" color="error" @click="deleting = row">Удалить</v-btn>
        </div>
      </template>
    </DataTable>
  </section>
  <RecordDialog v-if="editor" :resource="current" :row="editor.row" @close="editor = null" @saved="refresh" />
  <ActionDialog v-if="deleting" :title="'Удалить запись?'" :note="displayName(deleting)" danger
    :action="() => api(current + '/' + deleting.id + '/', { method: 'DELETE' })"
    @close="deleting = null" @done="refresh" />
</template>
