<script setup>
import { computed, ref } from 'vue'
import { ArrowUpRight, DoorOpen, PawPrint, Plus, Search, Trees } from '@lucide/vue'
import { api } from '../api.js'
import { useLoad } from '../useLoad.js'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'
import RecordDialog from '../components/RecordDialog.vue'

const creating = ref(false)
const query = ref('')
const species = ref(null)
const department = ref(null)
const { data, loading, error, reload } = useLoad(async () => {
  const [animals, species, departments, enclosures] = await Promise.all(
    ['animals/', 'species/', 'departments/', 'enclosures/'].map(path => api(path)),
  )
  return { animals, species, departments, enclosures: new Map(enclosures.map(row => [row.id, row])) }
})

const rows = computed(() => {
  const search = (query.value ?? '').trim().toLocaleLowerCase('ru')
  return (data.value?.animals ?? []).filter(row =>
    (row.name.toLocaleLowerCase('ru').includes(search) || row.inventory_number.toLocaleLowerCase('ru').includes(search))
    && (!species.value || row.species === species.value)
    && (!department.value || data.value.enclosures.get(row.enclosure)?.department === department.value))
})
const placed = computed(() => data.value?.animals.filter(row => row.enclosure).length ?? 0)
const columns = [
  { key: 'name', label: 'Животное' }, { key: 'species_name', label: 'Вид' },
  { key: 'enclosure_number', label: 'Вольер' }, { key: 'open', label: 'Карточка' },
]

function saved() {
  creating.value = false
  reload()
}
</script>

<template>
  <header class="registry-hero">
    <div class="hero-copy"><h1>Животные</h1><p>Реестр, размещение и история ухода</p></div>
  </header>

  <LoadState :loading="loading" :error="error" @retry="reload" />
  <template v-if="data">
    <div class="stats">
      <div class="stat"><PawPrint :size="20" aria-hidden="true" /><div><span>Всего животных</span><strong>{{ data.animals.length }}</strong></div></div>
      <div class="stat"><Trees :size="20" aria-hidden="true" /><div><span>В вольерах</span><strong>{{ placed }}</strong></div></div>
      <div class="stat"><DoorOpen :size="20" aria-hidden="true" /><div><span>Без вольера</span><strong>{{ data.animals.length - placed }}</strong></div></div>
    </div>

    <section class="panel">
      <div class="panel-title">
        <div><h2>Список животных</h2><span class="muted count">Найдено {{ rows.length }}</span></div>
        <v-btn color="primary" @click="creating = true"><Plus class="button-icon" :size="19" aria-hidden="true" />Добавить животное</v-btn>
      </div>
      <div class="filters">
        <v-text-field v-model="query" label="Кличка или учётный номер" hide-details clearable>
          <template #prepend-inner><Search :size="17" aria-hidden="true" /></template>
        </v-text-field>
        <v-select v-model="species" label="Вид" :items="data.species" item-title="common_name" item-value="id" clearable hide-details />
        <v-select v-model="department" label="Отдел" :items="data.departments" item-title="name" item-value="id" clearable hide-details />
      </div>
      <DataTable :columns="columns" :rows="rows" empty="По этим условиям животных нет">
        <template #name="{ row }">
          <RouterLink class="animal-link" :to="'/animals/' + row.id">{{ row.name }}</RouterLink>
          <div class="muted small">№ {{ row.inventory_number }}</div>
        </template>
        <template #enclosure_number="{ row }"><span :class="['status', { neutral: !row.enclosure }]">{{ row.enclosure_number || 'Без вольера' }}</span></template>
        <template #open="{ row }">
          <RouterLink :to="'/animals/' + row.id" :aria-label="'Открыть карточку животного ' + row.name" class="icon-link">
            <ArrowUpRight :size="19" aria-hidden="true" />
          </RouterLink>
        </template>
      </DataTable>
    </section>
  </template>
  <RecordDialog v-if="creating" resource="animals" @close="creating = false" @saved="saved" />
</template>
