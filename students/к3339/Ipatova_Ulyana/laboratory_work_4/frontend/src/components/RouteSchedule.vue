<script setup>
import { computed, ref, watch } from 'vue'
import apiClient from '../api/client.js'
import { todayInMoscow } from '../utils/driverDisplay.js'
import { displayShiftTime, shiftStatus } from '../utils/shiftDisplay.js'

const props = defineProps({
  routes: { type: Array, required: true },
  active: { type: Boolean, required: true },
})
const selectedRoute = ref('')
const selectedDate = ref(todayInMoscow())
const drivers = ref([])
const loading = ref(false)
const loadError = ref('')
let lastRequest = 0

const headers = [
  { title: 'Водитель', key: 'driver' },
  { title: 'Начало', key: 'start' },
  { title: 'Окончание', key: 'end' },
  { title: 'Плановый водитель', key: 'plannedDriver' },
  { title: 'Плановый автобус', key: 'plannedBus' },
  { title: 'Фактический водитель', key: 'actualDriver' },
  { title: 'Фактический автобус', key: 'actualBus' },
  { title: 'Статус', key: 'status' },
  { title: 'Причина отклонения', key: 'reason' },
]

const scheduleRows = computed(function buildRows() {
  const rows = []
  for (const driver of drivers.value) {
    if (driver.shifts.length === 0) {
      rows.push({
        id: `driver-${driver.driver_id}`,
        driver: driver.full_name,
        start: 'На выбранную дату смен нет',
      })
    }

    for (const shift of driver.shifts) {
      rows.push({
        id: `${driver.driver_id}-${shift.shift_id}`,
        driver: driver.full_name,
        start: displayShiftTime(shift.planned_start_at),
        end: displayShiftTime(shift.planned_end_at),
        plannedDriver: shift.planned_driver.full_name,
        plannedBus: shift.planned_bus.registration_number,
        actualDriver: shift.actual_driver?.full_name ?? '-',
        actualBus: shift.actual_bus?.registration_number ?? '-',
        status: shiftStatus(shift.status),
        reason: shift.deviation_reason_display || 'Без отклонения',
      })
    }
  }
  return rows
})

async function loadSchedule() {
  const request = ++lastRequest
  loadError.value = ''
  drivers.value = []

  if (!props.active || selectedRoute.value === '' || !selectedDate.value) {
    loading.value = false
    return
  }

  loading.value = true
  try {
    const response = await apiClient.get(`/api/routes/${selectedRoute.value}/drivers-schedule/`, {
      params: { date: selectedDate.value },
    })
    if (request === lastRequest) {
      drivers.value = response.data.drivers
    }
  } catch (error) {
    if (request === lastRequest) {
      loadError.value = error.userMessage
    }
  } finally {
    if (request === lastRequest) {
      loading.value = false
    }
  }
}

watch([selectedRoute, selectedDate, () => props.active], loadSchedule)
defineExpose({ loadSchedule })
</script>

<template>
  <v-card color="surface">
    <div class="schedule-filters pa-4">
      <v-select
        v-model="selectedRoute"
        :items="[{ title: 'Выберите маршрут', value: '' }, ...routes]"
        aria-label="Маршрут для графика"
        class="filter-select"
        color="primary"
        bg-color="surface"
        rounded="lg"
        density="comfortable"
        hide-details
      />
      <v-text-field
        v-model="selectedDate"
        type="date"
        aria-label="Дата графика по Москве"
        color="primary"
        bg-color="surface"
        rounded="lg"
        density="comfortable"
        required
        hide-details
      />
    </div>

    <v-alert v-if="loadError" type="error" variant="tonal" class="ma-4">
      {{ loadError }}
      <div class="mt-2">
        <v-btn variant="text" @click="loadSchedule">Повторить</v-btn>
      </div>
    </v-alert>
    <p v-else-if="selectedRoute === ''" class="pa-4">Выберите маршрут для просмотра графика.</p>
    <p v-else-if="!selectedDate" class="pa-4">Укажите дату графика.</p>
    <v-data-table
      v-else
      :headers="headers"
      :items="scheduleRows"
      :loading="loading"
      :items-per-page="-1"
      item-value="id"
      disable-sort
      hide-default-footer
      loading-text="Загрузка графика…"
      no-data-text="На выбранную дату водители не найдены."
    >
      <template #item.status="{ item }">
        <v-chip v-if="item.status" :color="item.status.color" size="small" variant="tonal">
          {{ item.status.title }}
        </v-chip>
      </template>
    </v-data-table>
  </v-card>
</template>

<style scoped>
.schedule-filters {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr);
  gap: 16px;
  border-bottom: 1px solid rgb(var(--v-theme-outline));
}

@media (max-width: 760px) {
  .schedule-filters {
    grid-template-columns: 1fr;
  }
}
</style>
