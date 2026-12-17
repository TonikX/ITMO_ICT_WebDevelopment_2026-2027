<template>
  <section class="analytics-page">
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-6"><div><div class="text-overline text-primary font-weight-bold">АНАЛИТИКА ЗООПАРКА</div><h1 class="text-h4 font-weight-bold">Отчеты и аналитика</h1><p class="text-body-2 text-medium-emphasis mt-1">Актуальные показатели формируются на основе данных Django API.</p></div><v-btn variant="tonal" prepend-icon="mdi-refresh" :loading="refreshing" @click="refreshAll">Обновить все</v-btn></div>
    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4" closable @click:close="errorMessage = ''" style="white-space:pre-line">{{ errorMessage }}</v-alert>
    <v-row class="mb-2">
      <v-col v-for="metric in metrics" :key="metric.label" cols="12" sm="6" lg="3"><v-card rounded="lg" elevation="0" border class="h-100"><v-card-text class="d-flex align-center ga-3"><v-avatar :color="metric.color" variant="tonal" rounded="lg"><v-icon :icon="metric.icon"/></v-avatar><div><div class="text-caption text-medium-emphasis">{{ metric.label }}</div><div class="text-h5 font-weight-bold">{{ metric.value }}</div></div></v-card-text></v-card></v-col>
    </v-row>
    <v-row>
      <v-col cols="12" lg="6"><v-card rounded="lg" elevation="0" border class="h-100"><v-card-title class="d-flex align-center justify-space-between pa-5"><span class="text-subtitle-1 font-weight-bold">Животные по отделам</span><v-btn icon="mdi-refresh" size="small" variant="text" :loading="loading['analytics/animals-by-department']" @click="loadReport('analytics/animals-by-department')"/></v-card-title><v-divider/><v-progress-linear v-if="loading['analytics/animals-by-department']" indeterminate/><v-card-text><div v-if="departmentRows.length" class="d-flex flex-column ga-4"><div v-for="row in departmentRows" :key="String(row.id_dept)" class="bar-row"><div class="d-flex justify-space-between mb-1"><span class="text-body-2">{{ row.name_dept }}</span><strong>{{ row.animal_count }}</strong></div><v-progress-linear :model-value="maxDepartmentCount ? Number(row.animal_count) / maxDepartmentCount * 100 : 0" color="primary" height="10" rounded/></div></div><div v-else class="text-body-2 text-medium-emphasis py-5 text-center">Нет данных для отображения.</div></v-card-text></v-card></v-col>
      <v-col cols="12" lg="6"><v-card rounded="lg" elevation="0" border class="h-100"><v-card-title class="d-flex align-center justify-space-between pa-5"><span class="text-subtitle-1 font-weight-bold">Аренда по организациям</span><v-btn icon="mdi-refresh" size="small" variant="text" :loading="loading['analytics/rentals-by-zoo']" @click="loadReport('analytics/rentals-by-zoo')"/></v-card-title><v-divider/><v-progress-linear v-if="loading['analytics/rentals-by-zoo']" indeterminate/><v-card-text><v-table v-if="rentalRows.length" density="comfortable"><thead><tr><th>Организация</th><th class="text-right">Животных</th><th class="text-right">Стоимость</th></tr></thead><tbody><tr v-for="row in rentalRows" :key="String(row.id_org)"><td>{{ row.name_org }}</td><td class="text-right">{{ row.total_animals }}</td><td class="text-right">{{ money(row.total_cost) }}</td></tr></tbody></v-table><div v-else class="text-body-2 text-medium-emphasis py-5 text-center">Нет данных для отображения.</div></v-card-text></v-card></v-col>
      <v-col cols="12" lg="6" v-for="report in secondaryReports" :key="report.endpoint"><v-card rounded="lg" elevation="0" border class="h-100"><v-card-title class="d-flex align-center justify-space-between pa-5"><div><div class="text-subtitle-1 font-weight-bold">{{ report.title }}</div><div class="text-caption text-medium-emphasis">{{ report.description }}</div></div><v-btn v-if="report.endpoint !== 'analytics/animals-in-same-building'" icon="mdi-refresh" variant="text" size="small" :loading="loading[report.endpoint]" @click="loadReport(report.endpoint)"/></v-card-title><v-divider/><v-progress-linear v-if="loading[report.endpoint]" indeterminate/><v-card-text>
        <div v-if="report.endpoint === 'analytics/animals-in-same-building'" class="d-flex flex-wrap align-start ga-2 mb-4"><v-select v-model="buildingAnimalId" :items="animalOptions" item-title="title" item-value="value" label="Выберите животное" placeholder="Начните с выбора животного" density="comfortable" variant="outlined" hide-details clearable :loading="animalsLoading" no-data-text="Животные не найдены" style="min-width:260px;flex:1"/><v-btn color="primary" :disabled="buildingAnimalId === null" :loading="loading[report.endpoint]" @click="loadReport(report.endpoint, buildingAnimalId)">Найти</v-btn></div>
        <template v-if="reportData[report.endpoint] !== undefined"><template v-if="report.endpoint === 'analytics/communal-animals'"><v-table v-if="arrayData(report.endpoint).length" density="comfortable"><thead><tr><th>Животное</th><th>Вольер</th><th>Тип</th></tr></thead><tbody><tr v-for="row in arrayData(report.endpoint)" :key="String(row.id_animal)"><td>{{ row.name }} <span class="text-caption text-medium-emphasis">#{{ row.id_animal }}</span></td><td>{{ objectValue(row.enclosure, 'num_enclosure') }}</td><td>{{ translate(row.enclosure?.type_enclosure) }}</td></tr></tbody></v-table><div v-else class="text-medium-emphasis text-body-2">Нет животных в коммунальных вольерах.</div></template>
          <template v-else-if="report.endpoint === 'analytics/empty-enclosures'"><v-table v-if="arrayData(report.endpoint).length" density="comfortable"><thead><tr><th>Вольер</th><th>Здание</th><th>Тип</th></tr></thead><tbody><tr v-for="row in arrayData(report.endpoint)" :key="String(row.id_enclosure)"><td>{{ row.num_enclosure }}</td><td>{{ objectValue(row.building, 'name_building') }}</td><td>{{ translate(row.type_enclosure) }}</td></tr></tbody></v-table><div v-else class="text-medium-emphasis text-body-2">Свободных вольеров нет.</div></template>
          <template v-else-if="report.endpoint === 'analytics/animals-in-same-building'"><div v-if="objectData(report.endpoint).animals"><div class="text-body-2 mb-3">Здание: <strong>{{ objectValue(objectData(report.endpoint).building, 'name_building') }}</strong>. Животные рядом с {{ objectValue(objectData(report.endpoint).target_animal, 'name') }}:</div><v-chip v-for="animal in (objectData(report.endpoint).animals as Record<string, unknown>[])" :key="String(animal.id_animal)" class="ma-1" variant="tonal">{{ animal.name }}</v-chip><div v-if="!(objectData(report.endpoint).animals as unknown[]).length" class="text-medium-emphasis">Других животных в здании нет.</div></div></template>
          <template v-else-if="report.endpoint === 'analytics/rental-report'"><div v-if="objectData(report.endpoint).overall_totals" class="d-flex flex-wrap ga-6 mb-4"><div><div class="text-caption text-medium-emphasis">Всего животных</div><div class="text-h5 font-weight-bold">{{ objectData(report.endpoint).overall_totals.total_animals }}</div></div><div><div class="text-caption text-medium-emphasis">Общая стоимость</div><div class="text-h5 font-weight-bold">{{ money(objectData(report.endpoint).overall_totals.total_rental_cost) }}</div></div></div><div class="text-subtitle-2 mb-2">По классам животных</div><v-table density="compact"><thead><tr><th>Класс</th><th>Животных</th><th>Стоимость</th></tr></thead><tbody><tr v-for="row in (objectData(report.endpoint).by_animal_class as Record<string, unknown>[] || [])" :key="String(row.animal_class)"><td>{{ translate(row.animal_class) }}</td><td>{{ row.total_animals }}</td><td>{{ money(row.total_cost) }}</td></tr></tbody></v-table></template></template>
        <div v-else class="text-body-2 text-medium-emphasis py-3">Отчет еще не загружен.</div>
      </v-card-text></v-card></v-col>
    </v-row>
    <div class="d-flex flex-wrap align-center ga-3 mt-5"><v-btn color="primary" prepend-icon="mdi-download" variant="tonal" :disabled="!Object.keys(reportData).length" @click="exportVisible">Экспортировать загруженные отчеты в JSON</v-btn><span class="text-caption text-medium-emphasis">Экспортируются только отчеты, успешно загруженные в текущем сеансе.</span></div>
  </section>
</template>
<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import api, { getApiError } from '@/api/http'
import { animalsApi, type Animal } from '@/api/animals'
type Row = Record<string, any>
const reports = [
  { endpoint: 'analytics/animals-by-department', title: 'Животные по отделам', description: 'Активное размещение по отделам.' },
  { endpoint: 'analytics/communal-animals', title: 'Коммунальные вольеры', description: 'Животные, размещенные совместно.' },
  { endpoint: 'analytics/animals-in-same-building', title: 'Животные в одном здании', description: 'Поиск животных, находящихся в здании с выбранным животным.' },
  { endpoint: 'analytics/empty-enclosures', title: 'Свободные вольеры', description: 'Вольеры без активного размещения.' },
  { endpoint: 'analytics/rentals-by-zoo', title: 'Аренда по организациям', description: 'Исходящая аренда по партнерам.' },
  { endpoint: 'analytics/rental-report', title: 'Итоговый отчет по аренде', description: 'Сводка по классам и организациям.' },
]
const secondaryReports = reports.filter(r => !['analytics/animals-by-department','analytics/rentals-by-zoo'].includes(r.endpoint))
const reportData = reactive<Record<string, any>>({}), loading = reactive<Record<string, boolean>>({}), errorMessage = ref(''), buildingAnimalId = ref<number | null>(null), refreshing = ref(false)
const animals = ref<Animal[]>([])
const animalsLoading = ref(false)
const animalOptions = computed(() => animals.value.map(animal => ({ value: animal.id_animal, title: `#${animal.id_animal} — ${animal.name}` })))
const departmentRows = computed<Row[]>(() => Array.isArray(reportData['analytics/animals-by-department']) ? reportData['analytics/animals-by-department'] : [])
const rentalRows = computed<Row[]>(() => Array.isArray(reportData['analytics/rentals-by-zoo']) ? reportData['analytics/rentals-by-zoo'] : [])
const maxDepartmentCount = computed(() => Math.max(0, ...departmentRows.value.map(r => Number(r.animal_count) || 0)))
const metrics = computed(() => [
  { label: 'Животных в отделах', value: departmentRows.value.reduce((sum, r) => sum + Number(r.animal_count || 0), 0), icon: 'mdi-paw', color: 'primary' },
  { label: 'Отделов в отчете', value: departmentRows.value.length, icon: 'mdi-domain', color: 'info' },
  { label: 'Свободных вольеров', value: Array.isArray(reportData['analytics/empty-enclosures']) ? reportData['analytics/empty-enclosures'].length : '—', icon: 'mdi-home-outline', color: 'success' },
  { label: 'Организаций-партнеров', value: rentalRows.value.length, icon: 'mdi-handshake-outline', color: 'warning' },
])
async function loadReport(endpoint: string, animalId?: number | null) {
  if (endpoint === 'analytics/animals-in-same-building' && (!animalId || animalId < 1)) {
    errorMessage.value = 'Сначала выберите животное.'
    return
  }
  loading[endpoint] = true
  errorMessage.value = ''
  try {
    const url = endpoint === 'analytics/animals-in-same-building'
      ? `/api/${endpoint}/${animalId}/`
      : `/api/${endpoint}/`
    const { data } = await api.get(url)
    reportData[endpoint] = data
  } catch (e) {
    errorMessage.value = getApiError(e)
  } finally {
    loading[endpoint] = false
  }
}
async function loadAnimals() {
  animalsLoading.value = true
  try {
    animals.value = await animalsApi.list()
  } catch (e) {
    errorMessage.value = getApiError(e)
  } finally {
    animalsLoading.value = false
  }
}
async function refreshAll() { refreshing.value = true; await Promise.all(reports.filter(r => r.endpoint !== 'analytics/animals-in-same-building').map(r => loadReport(r.endpoint))); refreshing.value = false }
function arrayData(endpoint: string): Row[] { return Array.isArray(reportData[endpoint]) ? reportData[endpoint] : [] }
function objectData(endpoint: string): Row { return reportData[endpoint] && !Array.isArray(reportData[endpoint]) ? reportData[endpoint] : {} }
function objectValue(value: unknown, key: string): string { return value && typeof value === 'object' ? String((value as Row)[key] ?? '—') : '—' }
function money(value: unknown): string { const n = Number(value); return Number.isFinite(n) ? new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 }).format(n) : '—' }
function translate(value: unknown): string { const map: Record<string,string> = { MAMMAL: 'Млекопитающие', BIRD: 'Птицы', REPTILE: 'Пресмыкающиеся', INDIVIDUAL: 'Индивидуальный', COMMUNAL: 'Коммунальный', IN: 'Входящая', OUT: 'Исходящая' }; return map[String(value)] ?? String(value ?? '—') }
function exportVisible() { const payload = JSON.stringify(reportData, null, 2); const blob = new Blob([payload], { type: 'application/json' }); const url = URL.createObjectURL(blob); const link = document.createElement('a'); link.href = url; link.download = 'zoo-analytics-reports.json'; link.click(); URL.revokeObjectURL(url) }
onMounted(async () => {
  await Promise.all([refreshAll(), loadAnimals()])
})
</script>
<style scoped>.analytics-page{max-width:1500px;margin:0 auto}.bar-row{min-width:0}</style>
