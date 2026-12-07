<script setup>
import { computed, ref } from 'vue'
import { ArrowLeft, Pencil, Plus } from '@lucide/vue'
import { api } from '../api.js'
import { displayDate, displayDateTime } from '../dates.js'
import { labels, displayName } from '../resources.js'
import { useLoad } from '../useLoad.js'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'
import RecordDialog from '../components/RecordDialog.vue'
import ActionDialog from '../components/ActionDialog.vue'

const props = defineProps({ id: { type: String, required: true } })
const editor = ref(null)
const removing = ref(null)
const byId = (rows, id) => rows.find(row => row.id === id)
const { data, loading, error, reload } = useLoad(async () => {
  const [animal, species, zones, zoos, enclosures, departments, neighbors, diets, assignments, keepers] = await Promise.all([
    `animals/${props.id}/`, 'species/', 'habitat-zones/', 'zoos/', 'enclosures/', 'departments/',
    `animals/${props.id}/building-neighbors/`, 'diets/', 'diet-assignments/', 'care-assignments/',
  ].map(path => api(path)))
  const kind = byId(species, animal.species)
  const seasonalResource = { bird: 'bird-winterings', reptile: 'reptile-hibernations' }[kind?.animal_class]
  const seasonal = seasonalResource ? await api(seasonalResource + '/') : []
  const belongs = row => row.animal === animal.id
  const enclosure = byId(enclosures, animal.enclosure)
  return {
    animal, kind, enclosure, zoos, zones, neighbors, seasonalResource,
    department: byId(departments, enclosure?.department),
    seasonal: seasonal.filter(belongs),
    diets: assignments.filter(belongs).map(row => ({ ...row, dietName: byId(diets, row.diet)?.name })),
    care: keepers.filter(belongs).map(row => {
      const employee = byId(animal.employees, row.employee)
      return { ...row, fullName: employee ? displayName(employee) : '—', role: employee?.role }
    }),
  }
})

const details = computed(() => {
  const { animal, zones, zoos, enclosure, department } = data.value
  return {
    species: animal.species_name, enclosure: enclosure?.number ?? 'Без вольера',
    department: department?.name, habitat_zone: byId(zones, animal.habitat_zone)?.name,
    owner_zoo: byId(zoos, animal.owner_zoo)?.name, birth_date: displayDate(animal.birth_date),
    sex: ({ female: 'Самка', male: 'Самец' })[animal.sex],
    purchase_seller_name: animal.purchase_seller_name, purchase_received_on: displayDate(animal.purchase_received_on),
  }
})

function cols(...keys) {
  return keys.map(key => ({ key, label: labels[key] ?? key }))
}
const actionColumn = { key: 'actions', label: 'Действия' }
const careColumns = [
  { key: 'fullName', label: 'Сотрудник' },
  { key: 'role', label: 'Роль', format: row => ({ keeper: 'Смотритель', vet: 'Ветеринар' })[row.role] ?? row.role },
  actionColumn,
]
const dietColumns = [
  { key: 'dietName', label: 'Рацион' },
  ...cols('started_at', 'ended_at').map(column => ({ ...column, format: row => displayDateTime(row[column.key]) })),
  actionColumn,
]
const seasonColumns = computed(() => [
  ...(data.value.seasonalResource === 'bird-winterings'
    ? [...cols('wintering_code', 'wintering_country'), ...cols('departure_date', 'arrival_date')
        .map(column => ({ ...column, format: row => displayDate(row[column.key]) }))]
    : cols('starts_on', 'ends_on').map(column => ({ ...column, format: row => displayDate(row[column.key]) }))),
  actionColumn,
])

function openEditor(resource, row) {
  if (resource === 'animals') {
    const current = data.value.enclosure
    const filters = current ? { enclosure: candidate => candidate.department === current.department } : {}
    editor.value = { resource, row, filters }
  } else {
    editor.value = { resource, row, fixed: { animal: data.value.animal.id } }
  }
}

function remove(resource, row) {
  removing.value = () => api(`${resource}/${row.id}/`, { method: 'DELETE' })
}

function refresh() {
  editor.value = null
  removing.value = null
  reload()
}
</script>

<template>
  <RouterLink class="back-link" to="/animals"><ArrowLeft :size="16" aria-hidden="true" /> К реестру</RouterLink>
  <LoadState :loading="loading" :error="error" @retry="reload" />
  <template v-if="data">
    <div class="page-heading">
      <div><h1>{{ data.animal.name }}</h1><p>{{ data.animal.species_name }} · Учётный номер {{ data.animal.inventory_number }}</p></div>
      <v-btn color="primary" @click="openEditor('animals', data.animal)"><Pencil :size="17" class="button-icon" aria-hidden="true" /> Изменить карточку</v-btn>
    </div>

    <section class="panel panel-padding mb-5">
      <h2>Учётные данные</h2>
      <dl class="facts">
        <div v-for="(value, key) in details" :key="key"><dt>{{ labels[key] }}</dt><dd>{{ value || '—' }}</dd></div>
      </dl>
      <p v-if="data.animal.care_notes" class="care-note"><strong>Заметка по уходу</strong><br>{{ data.animal.care_notes }}</p>
    </section>

    <div class="sections">
      <section class="panel">
        <div class="panel-title"><h2>Сотрудники</h2><v-btn size="small" variant="tonal" @click="openEditor('care-assignments')"><Plus :size="17" class="button-icon" aria-hidden="true" /> Назначить</v-btn></div>
        <DataTable :columns="careColumns" :rows="data.care">
          <template #actions="{ row }"><v-btn size="small" variant="text" @click="remove('care-assignments', row)">Снять</v-btn></template>
        </DataTable>
      </section>

      <section class="panel">
        <div class="panel-title"><h2>Рационы</h2><v-btn size="small" variant="tonal" @click="openEditor('diet-assignments')"><Plus :size="17" class="button-icon" aria-hidden="true" /> Добавить</v-btn></div>
        <DataTable :columns="dietColumns" :rows="data.diets">
          <template #actions="{ row }"><v-btn size="small" variant="text" @click="openEditor('diet-assignments', row)">Изменить</v-btn></template>
        </DataTable>
      </section>

      <section v-if="data.seasonalResource" class="panel">
        <div class="panel-title">
          <h2>{{ data.seasonalResource === 'bird-winterings' ? 'Зимовки' : 'Спячки' }}</h2>
          <v-btn size="small" variant="tonal" @click="openEditor(data.seasonalResource)"><Plus :size="17" class="button-icon" aria-hidden="true" /> Добавить</v-btn>
        </div>
        <DataTable :columns="seasonColumns" :rows="data.seasonal">
          <template #actions="{ row }"><v-btn size="small" variant="text" @click="openEditor(data.seasonalResource, row)">Изменить</v-btn></template>
        </DataTable>
      </section>

      <section class="panel">
        <div class="panel-title"><h2>В том же здании</h2></div>
        <DataTable :columns="cols('name', 'enclosure_number').map(column => ({ ...column, label: column.key === 'name' ? 'Животное' : 'Вольер' }))"
          :rows="data.neighbors" empty="Других животных в здании нет">
          <template #name="{ row }"><RouterLink :to="'/animals/' + row.id">{{ row.name }}</RouterLink></template>
        </DataTable>
      </section>
    </div>
  </template>

  <RecordDialog v-if="editor" v-bind="editor" @close="editor = null" @saved="refresh" />
  <ActionDialog v-if="removing" title="Снять назначение?" note="Сотрудник будет удалён из списка закреплённых за этим животным."
    :action="removing" danger @close="removing = null" @done="refresh" />
</template>
