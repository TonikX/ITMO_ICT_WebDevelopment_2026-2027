<script setup>
import { computed, onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import ParkReport from '../components/ParkReport.vue'
import { displayDate } from '../utils/driverDisplay.js'

const report = ref(null)
const driverClasses = ref([])
const loading = ref(true)
const loadError = ref('')

const classHeaders = [
  { title: 'Класс', key: 'class_name' },
  { title: 'Водителей', key: 'driver_count', align: 'end' },
]
const typeHeaders = [
  { title: 'Тип автобуса', key: 'type_name' },
  { title: 'Автобусов', key: 'bus_count', align: 'end' },
]

const summaryCards = computed(function getSummaryCards() {
  if (!report.value) {
    return []
  }

  const summary = report.value.summary
  return [
    { title: 'Суммарная длительность маршрутов, мин', value: summary.total_duration_minutes },
    { title: 'Работающих водителей', value: summary.total_driver_count },
    { title: 'Средний возраст водителей, лет', value: summary.average_driver_age_years },
    { title: 'Средний стаж водителей, мес.', value: summary.average_driver_experience_months },
  ]
})

async function loadReport() {
  loading.value = true
  loadError.value = ''

  try {
    const [reportResponse, classResponse] = await Promise.all([
      apiClient.get('/api/bus-types/park-report/'),
      apiClient.get('/api/driver-classes/driver-count/'),
    ])
    report.value = reportResponse.data
    driverClasses.value = classResponse.data
  } catch (error) {
    loadError.value = error.userMessage
    if (error.response?.status === 403) {
      loadError.value = 'У вашей учётной записи нет доступа к управлению автопарком.'
    }
  } finally {
    loading.value = false
  }
}

onMounted(loadReport)
</script>

<template>
  <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка отчётности" />
  <v-alert v-else-if="loadError" type="error" variant="tonal">
    {{ loadError }}
    <div class="mt-2">
      <v-btn variant="text" @click="loadReport">Повторить</v-btn>
    </div>
  </v-alert>

  <template v-else-if="report">
    <section class="mb-6" aria-labelledby="park-statistics-title">
      <div class="d-flex justify-space-between align-center flex-wrap ga-2 mb-4">
        <h2 id="park-statistics-title" class="text-h6">Статистика автопарка</h2>
        <p class="text-body-2 text-muted">
          Дата отчёта <time :datetime="report.report_date">{{ displayDate(report.report_date) }}</time>
        </p>
      </div>

      <div class="summary-grid mb-4">
        <v-card v-for="card in summaryCards" :key="card.title" color="surface" class="pa-4">
          <div class="text-body-2 text-muted mb-1">{{ card.title }}</div>
          <div class="text-h6 font-weight-bold">{{ card.value?.toLocaleString('ru-RU') ?? 'Нет данных' }}</div>
        </v-card>
      </div>

      <div class="statistics-tables">
        <v-card color="surface">
          <h3 class="text-subtitle-1 font-weight-bold px-4 pt-3">Водители по классам</h3>
          <v-data-table
            :headers="classHeaders"
            :items="driverClasses"
            :items-per-page="-1"
            item-value="class_id"
            density="compact"
            disable-sort
            hide-default-footer
            no-data-text="Классы водителей не найдены."
          />
        </v-card>
        <v-card color="surface">
          <h3 class="text-subtitle-1 font-weight-bold px-4 pt-3">Автобусы по типам</h3>
          <v-data-table
            :headers="typeHeaders"
            :items="report.bus_types"
            :items-per-page="-1"
            item-value="bus_type_id"
            density="compact"
            disable-sort
            hide-default-footer
            no-data-text="Типы автобусов не найдены."
          />
        </v-card>
      </div>
    </section>

    <ParkReport :bus-types="report.bus_types" />
  </template>
</template>

<style scoped>
.summary-grid,
.statistics-tables {
  display: grid;
  gap: 16px;
}

.summary-grid {
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.statistics-tables {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  align-items: start;
}

@media (max-width: 1150px) {
  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 599px) {
  .summary-grid,
  .statistics-tables {
    grid-template-columns: 1fr;
  }
}
</style>
