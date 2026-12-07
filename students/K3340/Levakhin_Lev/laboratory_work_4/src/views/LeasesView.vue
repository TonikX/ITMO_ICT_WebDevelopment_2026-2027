<script setup>
import { computed, ref } from 'vue'
import { Plus } from '@lucide/vue'
import { api } from '../api.js'
import { displayDate as date } from '../dates.js'
import { displayName } from '../resources.js'
import { useLoad } from '../useLoad.js'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'
import RecordDialog from '../components/RecordDialog.vue'
import ActionDialog from '../components/ActionDialog.vue'

const filter = ref('all')
const editor = ref(null)
const action = ref(null)
const tabs = [['all', 'Все договоры'], ['incoming', 'Входящие'], ['outgoing', 'Исходящие']]
const currency = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' })
const { data, loading, error, reload } = useLoad(async () => {
  const [leases, animals, zoos, enclosures] = await Promise.all(
    ['leases/', 'animals/', 'zoos/', 'enclosures/'].map(path => api(path)),
  )
  const zooById = new Map(zoos.map(zoo => [zoo.id, zoo]))
  const animalById = new Map(animals.map(animal => [animal.id, animal]))
  return {
    enclosures,
    leases: leases.map(row => {
      const outgoing = zooById.get(row.lessor)?.is_local
      return {
        ...row, animalName: animalById.get(row.animal)?.name,
        partner: zooById.get(outgoing ? row.lessee : row.lessor)?.name,
        direction: outgoing ? 'outgoing' : 'incoming',
      }
    }),
  }
})
const rows = computed(() => (data.value?.leases ?? []).filter(row => filter.value === 'all' || row.direction === filter.value))
const columns = [
  { key: 'animalName', label: 'Животное' }, { key: 'partner', label: 'Партнёр' },
  { key: 'direction', label: 'Тип', format: row => row.direction === 'outgoing' ? 'Исходящая' : 'Входящая' },
  { key: 'period', label: 'Срок', format: row => date(row.starts_on) + ' – ' + date(row.ends_on) },
  { key: 'total_cost', label: 'Стоимость', format: row => currency.format(row.total_cost) },
  { key: 'state', label: 'Состояние' }, { key: 'actions', label: 'Действия' },
]

function move(row, operation) {
  const transfer = operation === 'transfer'
  const arriving = transfer ? row.direction === 'incoming' : row.direction === 'outgoing'
  action.value = {
    title: transfer ? 'Передача животного' : 'Возврат животного',
    note: arriving ? 'Выберите вольер для заселения.' : 'Текущий вольер будет освобождён.',
    options: arriving ? data.value.enclosures.map(item => ({ title: displayName(item), value: item.id })) : undefined,
    action: enclosure => api(`leases/${row.id}/${operation}/`, {
      method: 'POST', body: arriving ? { enclosure } : {},
    }),
  }
}
function refresh() {
  editor.value = null
  action.value = null
  reload()
}
</script>

<template>
  <div class="page-heading">
    <div><h1>Аренда</h1><p>Договоры, передача и возврат животных</p></div>
    <v-btn color="primary" @click="editor = {}"><Plus :size="18" class="button-icon" aria-hidden="true" /> Новый договор</v-btn>
  </div>
  <div class="tabs" aria-label="Тип договора">
    <button v-for="[key, label] in tabs" :key="key" :class="{ active: filter === key }" :aria-pressed="filter === key"
      type="button" @click="filter = key">{{ label }}</button>
  </div>
  <LoadState :loading="loading" :error="error" @retry="reload" />
  <section v-if="data" class="panel">
    <div class="panel-title"><h2>Договоры</h2><span class="muted count">Найдено {{ rows.length }}</span></div>
    <DataTable :columns="columns" :rows="rows" empty="Договоров в этом разделе нет">
      <template #animalName="{ row }"><RouterLink :to="'/animals/' + row.animal">{{ row.animalName || 'Карточка' }}</RouterLink></template>
      <template #state="{ row }">
        <span :class="['status', { neutral: row.returned_at || !row.transferred_at }]">
          {{ row.returned_at ? 'Возвращён' : row.transferred_at ? 'Действует' : 'Запланирован' }}
        </span>
        <div v-if="row.transferred_at" class="muted small mt-1">Передан {{ date(row.transferred_at) }}</div>
        <div v-if="row.returned_at" class="muted small">Возвращён {{ date(row.returned_at) }}</div>
      </template>
      <template #actions="{ row }">
        <div v-if="!row.transferred_at" class="row-actions">
          <v-btn variant="text" size="small" @click="editor = { row }">Изменить</v-btn>
          <v-btn variant="tonal" size="small" @click="move(row, 'transfer')">Передать</v-btn>
        </div>
        <v-btn v-else-if="!row.returned_at" variant="tonal" size="small" @click="move(row, 'return')">Вернуть</v-btn>
        <span v-else class="muted">—</span>
      </template>
    </DataTable>
  </section>
  <RecordDialog v-if="editor" resource="leases" :row="editor.row" @close="editor = null" @saved="refresh" />
  <ActionDialog v-if="action" v-bind="action" @close="action = null" @done="refresh" />
</template>
