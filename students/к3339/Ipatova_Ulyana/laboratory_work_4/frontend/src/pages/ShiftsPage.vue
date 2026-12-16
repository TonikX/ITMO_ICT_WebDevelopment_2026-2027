<script setup>
import { computed, onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import RouteSchedule from '../components/RouteSchedule.vue'
import ShiftFormDialog from '../components/ShiftFormDialog.vue'
import { fullName } from '../utils/driverDisplay.js'
import { displayShiftTime, moscowDayRange, shiftReasons, shiftStatus, shiftStatuses } from '../utils/shiftDisplay.js'

const shifts = ref([])
const assignments = ref([])
const drivers = ref([])
const buses = ref([])
const routes = ref([])
const loading = ref(true)
const loadError = ref('')
const mode = ref('table')
const schedule = ref(null)
const formOpen = ref(false)
const selectedShift = ref(null)
const formAction = ref('edit')

const defaultFilters = { date: '', driver: '', bus: '', route: '', status: '' }
const filters = ref({ ...defaultFilters })

const headers = [
  { title: 'Начало', key: 'start' },
  { title: 'Окончание', key: 'end' },
  { title: 'Маршрут', key: 'routeName' },
  { title: 'Плановый водитель', key: 'plannedDriver' },
  { title: 'Плановый автобус', key: 'plannedBus' },
  { title: 'Фактический водитель', key: 'actualDriver' },
  { title: 'Фактический автобус', key: 'actualBus' },
  { title: 'Статус', key: 'status' },
  { title: 'Причина отклонения', key: 'reason' },
  { title: 'Действия', key: 'actions', align: 'end' },
]

function optionTitle(options, id) {
  const option = options.find(item => item.value === id)
  return option?.title ?? '-'
}

const assignmentOptions = computed(function labelAssignments() {
  return assignments.value.map(assignment => ({
    title: [
      optionTitle(drivers.value, assignment.driver),
      optionTitle(buses.value, assignment.bus),
      optionTitle(routes.value, assignment.route),
    ].join(' · '),
    value: assignment.assignment_id,
    driver: assignment.driver,
    bus: assignment.bus,
  }))
})

const visibleShifts = computed(function filterShifts() {
  const selected = filters.value
  const day = selected.date ? moscowDayRange(selected.date) : null
  const rows = []

  for (const shift of shifts.value) {
    const assignment = assignments.value.find(item => item.assignment_id === shift.assignment)
    if (day && (Date.parse(shift.planned_start_at) >= day.end || Date.parse(shift.planned_end_at) <= day.start)) {
      continue
    }
    if (selected.driver !== '' && selected.driver !== assignment?.driver && selected.driver !== shift.actual_driver) {
      continue
    }
    if (selected.bus !== '' && selected.bus !== assignment?.bus && selected.bus !== shift.actual_bus) {
      continue
    }
    if (selected.route !== '' && selected.route !== assignment?.route) {
      continue
    }
    if (selected.status !== '' && selected.status !== shift.status) {
      continue
    }

    rows.push({
      shift,
      start: displayShiftTime(shift.planned_start_at),
      end: displayShiftTime(shift.planned_end_at),
      routeName: optionTitle(routes.value, assignment?.route),
      plannedDriver: optionTitle(drivers.value, assignment?.driver),
      plannedBus: optionTitle(buses.value, assignment?.bus),
      actualDriver: optionTitle(drivers.value, shift.actual_driver),
      actualBus: optionTitle(buses.value, shift.actual_bus),
      status: shiftStatus(shift.status),
      reason: optionTitle(shiftReasons, shift.deviation_reason),
    })
  }
  return rows
})

async function loadShifts() {
  loading.value = true
  loadError.value = ''

  try {
    const [shiftList, assignmentList, driverList, busList, routeList] = await Promise.all([
      apiClient.get('/api/shifts/'),
      apiClient.get('/api/assignments/'),
      apiClient.get('/api/drivers/'),
      apiClient.get('/api/buses/'),
      apiClient.get('/api/routes/'),
    ])

    shifts.value = shiftList.data
    assignments.value = assignmentList.data
    drivers.value = driverList.data.map(driver => ({ title: fullName(driver), value: driver.driver_id }))
    buses.value = busList.data.map(bus => ({ title: bus.registration_number, value: bus.bus_id }))
    routes.value = routeList.data.map(route => ({
      title: `№${route.route_number} ${route.start_point} - ${route.end_point}`,
      value: route.route_id,
    }))
  } catch (error) {
    loadError.value = error.userMessage
    if (error.response?.status === 403) {
      loadError.value = 'У вашей учётной записи нет доступа к управлению автопарком.'
    }
  } finally {
    loading.value = false
  }
}

function openForm(shift = null, action = 'edit') {
  selectedShift.value = shift
  formAction.value = action
  formOpen.value = true
}

function closeForm() {
  let buttonId = 'add-shift'
  if (selectedShift.value) {
    buttonId = `shift-actions-${selectedShift.value.shift_id}`
  }
  formOpen.value = false
  selectedShift.value = null
  const focusTarget = document.getElementById(buttonId) || document.getElementById('shift-date-filter')
  focusTarget?.focus()
}

function showSavedShift(shift) {
  const index = shifts.value.findIndex(item => item.shift_id === shift.shift_id)
  if (index === -1) {
    shifts.value.push(shift)
  } else {
    shifts.value[index] = shift
  }
  if (mode.value === 'schedule') {
    schedule.value?.loadSchedule()
  }
}

onMounted(loadShifts)
</script>

<template>
  <div class="d-flex flex-column align-end ga-2 mb-4">
    <v-btn id="add-shift" color="primary" :disabled="loading || !!loadError || !assignments.length" @click="openForm()">
      Добавить смену
    </v-btn>
    <v-btn v-if="mode === 'table' && !loadError" variant="text" color="primary" @click="filters = { ...defaultFilters }">
      Сбросить фильтры
    </v-btn>
  </div>

  <v-alert v-if="loadError" type="error" variant="tonal">
    {{ loadError }}
    <div class="mt-2">
      <v-btn variant="text" @click="loadShifts">Повторить</v-btn>
    </div>
  </v-alert>

  <template v-else>
    <div class="d-flex flex-wrap ga-2 mb-4" role="group" aria-label="Вид графика работы">
      <v-btn
        :variant="mode === 'table' ? 'flat' : 'outlined'"
        :aria-pressed="mode === 'table'"
        color="primary"
        @click="mode = 'table'"
      >
        Таблица смен
      </v-btn>
      <v-btn
        :variant="mode === 'schedule' ? 'flat' : 'outlined'"
        :aria-pressed="mode === 'schedule'"
        color="primary"
        @click="mode = 'schedule'"
      >
        График по маршруту
      </v-btn>
    </div>

    <v-card v-show="mode === 'table'" color="surface">
      <div class="shift-filters pa-4">
        <div class="filter-fields">
          <v-text-field
            id="shift-date-filter"
            v-model="filters.date"
            type="date"
            aria-label="Дата смены по Москве"
            color="primary"
            bg-color="surface"
            rounded="lg"
            density="comfortable"
            clearable
            hide-details
          />
          <v-select
            v-model="filters.driver"
            :items="[{ title: 'Все водители', value: '' }, ...drivers]"
            aria-label="Плановый или фактический водитель"
            class="filter-select"
            color="primary"
            bg-color="surface"
            rounded="lg"
            density="comfortable"
            hide-details
          />
          <v-select
            v-model="filters.bus"
            :items="[{ title: 'Все автобусы', value: '' }, ...buses]"
            aria-label="Плановый или фактический автобус"
            class="filter-select"
            color="primary"
            bg-color="surface"
            rounded="lg"
            density="comfortable"
            hide-details
          />
          <v-select
            v-model="filters.route"
            :items="[{ title: 'Все маршруты', value: '' }, ...routes]"
            aria-label="Маршрут смены"
            class="filter-select"
            color="primary"
            bg-color="surface"
            rounded="lg"
            density="comfortable"
            hide-details
          />
          <v-select
            v-model="filters.status"
            :items="[{ title: 'Все статусы', value: '' }, ...shiftStatuses]"
            aria-label="Статус смены"
            class="filter-select"
            color="primary"
            bg-color="surface"
            rounded="lg"
            density="comfortable"
            hide-details
          />
        </div>
      </div>

      <v-data-table
        :headers="headers"
        :items="visibleShifts"
        :loading="loading"
        :items-per-page="-1"
        item-value="shift.shift_id"
        disable-sort
        hide-default-footer
        loading-text="Загрузка рабочих смен…"
      >
        <template #item.status="{ item }">
          <v-chip :color="item.status.color" size="small" variant="tonal">{{ item.status.title }}</v-chip>
        </template>
        <template #item.actions="{ item }">
          <v-menu>
            <template #activator="{ props }">
              <v-btn
                v-bind="props"
                :id="`shift-actions-${item.shift.shift_id}`"
                variant="text"
                color="primary"
                :aria-label="`Действия: смена №${item.shift.shift_id}`"
              >
                Действия
              </v-btn>
            </template>
            <v-list density="compact">
              <v-list-item title="Редактировать" @click="openForm(item.shift)" />
              <v-list-item title="Изменить статус" @click="openForm(item.shift, 'status')" />
              <v-list-item title="Оформить замену" @click="openForm(item.shift, 'replacement')" />
            </v-list>
          </v-menu>
        </template>
        <template #no-data>
          <div class="pa-4">
            <span v-if="shifts.length === 0">Рабочие смены не найдены.</span>
            <span v-else>По заданным условиям ничего не найдено.</span>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <RouteSchedule v-show="mode === 'schedule'" ref="schedule" :active="mode === 'schedule'" :routes="routes" />
  </template>

  <ShiftFormDialog
    v-if="formOpen"
    :shift="selectedShift"
    :action="formAction"
    :assignments="assignmentOptions"
    :drivers="drivers"
    :buses="buses"
    @close="closeForm"
    @saved="showSavedShift"
  />
</template>

<style scoped>
.shift-filters {
  border-bottom: 1px solid rgb(var(--v-theme-outline));
}

.filter-fields {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 16px;
}

@media (max-width: 1200px) {
  .filter-fields {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .filter-fields {
    grid-template-columns: 1fr;
  }
}
</style>
