<script setup>
import { computed, ref, watch } from 'vue'
import apiClient from '../api/client.js'
import { readFormErrors } from '../api/formErrors.js'
import { todayInMoscow } from '../utils/driverDisplay.js'

const selectedDate = ref(todayInMoscow())
const selectedReason = ref('')
const buses = ref([])
const loading = ref(false)
const loadError = ref('')
let lastRequest = 0

const headers = [
  { title: 'Государственный номер', key: 'registration_number' },
  { title: 'Тип автобуса', key: 'bus_type' },
  { title: 'Причины невыхода', key: 'reasons' },
]

const breakdownReason = 'Неисправность автобуса'
const reasonOptions = [
  { title: 'Все причины', value: '' },
  { title: breakdownReason, value: breakdownReason },
  { title: 'Отсутствие водителя', value: 'Отсутствие водителя' },
]

const visibleBuses = computed(function filterBuses() {
  if (selectedReason.value === '') {
    return buses.value
  }
  return buses.value.filter(bus => bus.reasons.includes(selectedReason.value))
})

async function loadBuses() {
  const request = ++lastRequest
  const date = selectedDate.value
  loadError.value = ''
  buses.value = []

  if (!date) {
    loading.value = false
    return
  }

  loading.value = true
  try {
    const response = await apiClient.get('/api/buses/not-on-line/', { params: { date } })
    // При быстром выборе дат показываем ответ только для последнего запроса.
    if (request === lastRequest) {
      buses.value = response.data
    }
  } catch (error) {
    if (request === lastRequest) {
      const formError = readFormErrors(error, { date: 'Проверьте выбранную дату.' })
      loadError.value = formError.fields.date?.join(' ') || formError.message
    }
  } finally {
    if (request === lastRequest) {
      loading.value = false
    }
  }
}

function resetFilters() {
  selectedDate.value = todayInMoscow()
  selectedReason.value = ''
}

watch(selectedDate, loadBuses, { immediate: true })
</script>

<template>
  <div class="d-flex justify-end mb-4">
    <v-btn variant="text" color="primary" @click="resetFilters">
      Сбросить фильтры
    </v-btn>
  </div>

  <v-card color="surface">
    <div class="absence-filters pa-4">
      <v-text-field
        v-model="selectedDate"
        type="date"
        aria-label="Дата невыхода по Москве"
        color="primary"
        bg-color="surface"
        rounded="lg"
        density="comfortable"
        required
        hide-details
      />
      <v-select
        v-model="selectedReason"
        :items="reasonOptions"
        aria-label="Причина невыхода"
        class="filter-select"
        color="primary"
        bg-color="surface"
        rounded="lg"
        density="comfortable"
        hide-details
      />
    </div>

    <v-alert v-if="loadError" type="error" variant="tonal" class="ma-4">
      {{ loadError }}
      <div class="mt-2">
        <v-btn variant="text" @click="loadBuses">Повторить</v-btn>
      </div>
    </v-alert>
    <p v-else-if="!selectedDate" class="pa-4">Укажите дату.</p>
    <v-data-table
      v-else
      :headers="headers"
      :items="visibleBuses"
      :loading="loading"
      :items-per-page="-1"
      item-value="bus_id"
      disable-sort
      hide-default-footer
      loading-text="Загрузка сведений о невыходах…"
    >
      <template #item.reasons="{ item }">
        <div class="d-flex flex-wrap ga-2 py-2">
          <v-chip
            v-for="reason in item.reasons"
            :key="reason"
            :color="reason === breakdownReason ? 'error' : 'muted'"
            size="small"
            variant="tonal"
          >
            {{ reason }}
          </v-chip>
        </div>
      </template>
      <template #no-data>
        <div class="pa-4">
          <span v-if="buses.length === 0">За выбранную дату невыходов нет.</span>
          <span v-else>По выбранной причине невыходов нет.</span>
        </div>
      </template>
    </v-data-table>
  </v-card>
</template>

<style scoped>
.absence-filters {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.4fr);
  gap: 16px;
  border-bottom: 1px solid rgb(var(--v-theme-outline));
}

@media (max-width: 760px) {
  .absence-filters {
    grid-template-columns: 1fr;
  }
}
</style>
