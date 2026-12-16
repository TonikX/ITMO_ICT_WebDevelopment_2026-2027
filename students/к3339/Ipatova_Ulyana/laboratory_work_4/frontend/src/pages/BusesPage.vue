<script setup>
import { computed, onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import BusFormDialog from '../components/BusFormDialog.vue'
import BusWriteOffDialog from '../components/BusWriteOffDialog.vue'
import { findBusType, operationStatus } from '../utils/busDisplay.js'
import { displayDate, todayInMoscow } from '../utils/driverDisplay.js'

const buses = ref([])
const types = ref([])
const loading = ref(true)
const loadError = ref('')
const today = ref(todayInMoscow())
const search = ref('')
const selectedType = ref('')
const selectedStatus = ref('')
const formOpen = ref(false)
const editingBus = ref(null)
const writingOffBus = ref(null)

const headers = [
  { title: 'Госномер', key: 'registrationNumber' },
  { title: 'Тип автобуса', key: 'typeName' },
  { title: 'Вместимость', key: 'capacity' },
  { title: 'Дата поступления', key: 'arrivalDate' },
  { title: 'Дата списания', key: 'writeOffDate' },
  { title: 'Статус эксплуатации', key: 'status' },
  { title: 'Действия', key: 'actions', align: 'end' },
]

const statusOptions = [
  { title: 'Все статусы', value: '' },
  { title: 'В эксплуатации', value: 'operating' },
  { title: 'Списаны', value: 'written-off' },
]

const typeOptions = computed(function buildTypeOptions() {
  const options = [{ title: 'Все типы', value: '' }]
  for (const type of types.value) {
    options.push({ title: type.type_name, value: type.bus_type_id })
  }
  return options
})

const visibleBuses = computed(function filterBuses() {
  const query = search.value.trim().toLowerCase()
  const rows = []

  for (const bus of buses.value) {
    if (!bus.registration_number.toLowerCase().includes(query)) {
      continue
    }
    if (selectedType.value !== '' && bus.bus_type !== selectedType.value) {
      continue
    }

    const status = operationStatus(bus, today.value)
    if (selectedStatus.value !== '' && status.value !== selectedStatus.value) {
      continue
    }

    const type = findBusType(types.value, bus.bus_type)
    let typeName = '-'
    let capacity = '-'
    if (type) {
      typeName = type.type_name
      capacity = `${type.capacity} чел.`
    }

    rows.push({
      bus,
      registrationNumber: bus.registration_number,
      typeName,
      capacity,
      arrivalDate: displayDate(bus.arrival_date),
      writeOffDate: displayDate(bus.write_off_date),
      status,
    })
  }
  return rows
})

async function loadBuses() {
  loading.value = true
  loadError.value = ''

  try {
    const responses = await Promise.all([
      apiClient.get('/api/buses/'),
      apiClient.get('/api/bus-types/'),
    ])
    buses.value = responses[0].data
    types.value = responses[1].data
    today.value = todayInMoscow()
  } catch (error) {
    loadError.value = error.userMessage
    if (error.response?.status === 403) {
      loadError.value = 'У вашей учётной записи нет доступа к управлению автопарком.'
    }
  } finally {
    loading.value = false
  }
}

function openBusForm(bus) {
  editingBus.value = bus
  formOpen.value = true
}

function closeBusDialog() {
  const busId = editingBus.value?.bus_id ?? writingOffBus.value?.bus_id
  const buttonId = busId ? `bus-actions-${busId}` : 'add-bus'
  editingBus.value = null
  writingOffBus.value = null
  formOpen.value = false

  const button = document.getElementById(buttonId)
  if (button && !button.disabled) {
    button.focus()
  } else {
    document.getElementById('bus-search')?.focus()
  }
}

function resetFilters() {
  search.value = ''
  selectedType.value = ''
  selectedStatus.value = ''
}

onMounted(loadBuses)
</script>

<template>
  <div class="d-flex flex-column align-end ga-2 mb-4">
    <v-btn id="add-bus" color="primary" :disabled="loading || !!loadError || types.length === 0" @click="openBusForm(null)">
      Добавить автобус
    </v-btn>
    <v-btn v-if="!loadError" variant="text" color="primary" @click="resetFilters">
      Сбросить фильтры
    </v-btn>
  </div>

  <v-alert v-if="loadError" type="error" variant="tonal">
    {{ loadError }}
    <div class="mt-2">
      <v-btn variant="text" @click="loadBuses">Повторить</v-btn>
    </div>
  </v-alert>

  <v-card v-else color="surface">
    <div class="bus-filters pa-4">
      <v-text-field
        id="bus-search"
        v-model="search"
        name="bus-search"
        label="Поиск по регистрационному номеру"
        density="comfortable"
        hide-details
      />
      <v-select
        v-model="selectedType"
        :items="typeOptions"
        aria-label="Тип автобуса"
        class="filter-select"
        color="primary"
        bg-color="surface"
        rounded="lg"
        density="comfortable"
        hide-details
      />
      <v-select
        v-model="selectedStatus"
        :items="statusOptions"
        aria-label="Статус эксплуатации"
        class="filter-select"
        color="primary"
        bg-color="surface"
        rounded="lg"
        density="comfortable"
        hide-details
      />
    </div>

    <v-data-table
      :headers="headers"
      :items="visibleBuses"
      :loading="loading"
      :items-per-page="-1"
      item-value="bus.bus_id"
      disable-sort
      hide-default-footer
      loading-text="Загрузка автобусов…"
    >
      <template #item.status="{ item }">
        <v-chip :color="item.status.color" size="small" variant="tonal">{{ item.status.label }}</v-chip>
      </template>
      <template #item.actions="{ item }">
        <v-menu>
          <template #activator="{ props }">
            <v-btn
              v-bind="props"
              :id="`bus-actions-${item.bus.bus_id}`"
              variant="text"
              color="primary"
              :aria-label="`Действия: ${item.registrationNumber}`"
            >
              Действия
            </v-btn>
          </template>
          <v-list density="compact">
            <v-list-item title="Редактировать" @click="openBusForm(item.bus)" />
            <v-list-item
              v-if="item.status.value === 'operating' || item.bus.write_off_date"
              :title="item.bus.write_off_date ? 'Изменить дату списания' : 'Оформить списание'"
              class="text-error"
              @click="writingOffBus = item.bus"
            />
          </v-list>
        </v-menu>
      </template>
      <template #no-data>
        <div class="pa-4">
          <span v-if="buses.length === 0">Автобусы не найдены.</span>
          <span v-else>По заданным условиям ничего не найдено.</span>
        </div>
      </template>
    </v-data-table>
  </v-card>

  <BusFormDialog
    v-if="formOpen"
    :bus="editingBus"
    :types="types"
    @close="closeBusDialog"
    @saved="loadBuses"
  />
  <BusWriteOffDialog
    v-if="writingOffBus"
    :bus="writingOffBus"
    @close="closeBusDialog"
    @saved="loadBuses"
  />
</template>

<style scoped>
.bus-filters {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) repeat(2, minmax(0, 1fr));
  gap: 16px;
  border-bottom: 1px solid rgb(var(--v-theme-outline));
}

@media (max-width: 760px) {
  .bus-filters {
    grid-template-columns: 1fr;
  }
}
</style>
