<script setup>
import { computed, ref } from 'vue'
import { api } from '../api.js'
import { useLoad } from '../useLoad.js'
import DataTable from '../components/DataTable.vue'
import LoadState from '../components/LoadState.vue'

const section = ref('placement')
const money = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' })
const count = { key: 'animal_count', label: 'Животных' }
const cost = { key: 'total_cost', label: 'Стоимость', format: row => money.format(row.total_cost) }
const col = (key, label) => ({ key, label })
const { data, loading, error, reload } = useLoad(async () => {
  const [counts, shared, empty, incoming, outgoing, departments] = await Promise.all([
    'reports/department-counts/', 'reports/shared-enclosures/', 'reports/empty-enclosures/',
    'reports/incoming-leases/', 'reports/outgoing-leases/', 'departments/',
  ].map(path => api(path)))
  const names = new Map(departments.map(row => [row.id, row.name]))
  return { counts, shared, empty: empty.map(row => ({ ...row, departmentName: names.get(row.department) })), incoming, outgoing }
})

const reports = computed(() => section.value === 'placement' ? [
  { title: 'Животные по отделам', rows: data.value.counts, columns: [col('name', 'Отдел'), count] },
  { title: 'Пустые вольеры', rows: data.value.empty, columns: [col('departmentName', 'Отдел'), col('number', 'Вольер'), col('capacity', 'Мест')] },
  { title: 'Животные в общих вольерах', rows: data.value.shared, columns: [col('name', 'Животное'), col('species_name', 'Вид'), col('enclosure_number', 'Вольер')] },
] : [
  { title: 'Входящая аренда по владельцам', rows: data.value.incoming, columns: [col('lessor__name', 'Зоопарк'), count, cost] },
  { title: 'Исходящая аренда по группам', rows: data.value.outgoing.by_group, columns: [col('animal__species__report_group', 'Группа'), count, cost] },
  { title: 'Исходящая аренда по зоопаркам', rows: data.value.outgoing.by_zoo, columns: [col('lessee__name', 'Зоопарк'), count, cost] },
  { title: 'Итого по исходящей аренде', rows: [data.value.outgoing.total], columns: [count, cost] },
])
</script>

<template>
  <div class="page-heading"><div><h1>Отчёты</h1><p>Размещение животных и действующая аренда</p></div></div>
  <div class="tabs" aria-label="Виды отчётов">
    <button type="button" :class="{ active: section === 'placement' }" :aria-pressed="section === 'placement'" @click="section = 'placement'">Размещение</button>
    <button type="button" :class="{ active: section === 'lease' }" :aria-pressed="section === 'lease'" @click="section = 'lease'">Аренда</button>
  </div>
  <LoadState :loading="loading" :error="error" @retry="reload" />
  <div v-if="data" class="sections">
    <section v-for="report in reports" :key="report.title" class="panel">
      <div class="panel-title"><h2>{{ report.title }}</h2></div>
      <DataTable :columns="report.columns" :rows="report.rows">
        <template #name="{ row }">
          <RouterLink v-if="row.inventory_number" :to="'/animals/' + row.id">{{ row.name }}</RouterLink>
          <template v-else>{{ row.name }}</template>
        </template>
      </DataTable>
    </section>
  </div>
</template>
