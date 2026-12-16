<script setup>
import { computed, onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import AssignmentEndDialog from '../components/AssignmentEndDialog.vue'
import AssignmentFormDialog from '../components/AssignmentFormDialog.vue'
import { displayDate, fullName, todayInMoscow } from '../utils/driverDisplay.js'

const assignments = ref([])
const driverOptions = ref([])
const busOptions = ref([])
const routeOptions = ref([])
const loading = ref(true)
const loadError = ref('')
const selectedStatus = ref('')
const activeDialog = ref('')
const selectedRow = ref(null)

const headers = [
  { title: 'Водитель', key: 'driverName' },
  { title: 'Автобус', key: 'busName' },
  { title: 'Маршрут', key: 'routeName' },
  { title: 'Начало', key: 'startDate' },
  { title: 'Окончание', key: 'endDate' },
  { title: 'Статус', key: 'status' },
  { title: 'Действия', key: 'actions', align: 'end' },
]

const statusOptions = [
  { title: 'Все закрепления', value: '' },
  { title: 'Действующие', value: 'current' },
  { title: 'Завершённые', value: 'history' },
  { title: 'Будущие', value: 'future' },
]

function assignmentStatus(assignment, today) {
  if (assignment.start_date > today) {
    return { value: 'future', title: 'Будущее', color: 'muted' }
  }
  if (assignment.end_date && assignment.end_date < today) {
    return { value: 'history', title: 'Завершено', color: 'muted' }
  }
  return { value: 'current', title: 'Действует', color: 'success' }
}

function optionTitle(options, id) {
  const option = options.find(item => item.value === id)
  return option?.title ?? '-'
}

const visibleAssignments = computed(function filterAssignments() {
  const today = todayInMoscow()
  const rows = []
  for (const assignment of assignments.value) {
    const status = assignmentStatus(assignment, today)
    if (selectedStatus.value !== '' && selectedStatus.value !== status.value) {
      continue
    }
    let endDate = 'Без даты окончания'
    if (assignment.end_date) {
      endDate = displayDate(assignment.end_date)
    }
    rows.push({
      assignment,
      driverName: optionTitle(driverOptions.value, assignment.driver),
      busName: optionTitle(busOptions.value, assignment.bus),
      routeName: optionTitle(routeOptions.value, assignment.route),
      startDate: displayDate(assignment.start_date),
      endDate,
      status,
    })
  }
  return rows
})

async function loadAssignments() {
  loading.value = true
  loadError.value = ''

  try {
    const [assignmentList, driverList, busList, routeList] = await Promise.all([
      apiClient.get('/api/assignments/'),
      apiClient.get('/api/drivers/'),
      apiClient.get('/api/buses/'),
      apiClient.get('/api/routes/'),
    ])

    assignments.value = assignmentList.data
    driverOptions.value = driverList.data.map(driver => ({ title: fullName(driver), value: driver.driver_id }))
    busOptions.value = busList.data.map(bus => ({ title: bus.registration_number, value: bus.bus_id }))
    routeOptions.value = routeList.data.map(route => ({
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

function openDialog(dialog, row = null) {
  selectedRow.value = row
  activeDialog.value = dialog
}

function closeDialog() {
  let buttonId = 'add-assignment'
  if (selectedRow.value) {
    buttonId = `assignment-actions-${selectedRow.value.assignment.assignment_id}`
  }
  activeDialog.value = ''
  selectedRow.value = null
  const button = document.getElementById(buttonId)
  const filter = document.getElementById('assignment-status-filter')
  const focusTarget = button || filter
  focusTarget?.focus()
}

function showSavedAssignment(assignment) {
  const index = assignments.value.findIndex(item => item.assignment_id === assignment.assignment_id)
  if (index === -1) {
    assignments.value.push(assignment)
  } else {
    assignments.value[index] = assignment
  }
}

onMounted(loadAssignments)
</script>

<template>
  <div class="d-flex flex-column align-end ga-2 mb-4">
    <v-btn
      id="add-assignment"
      color="primary"
      :disabled="loading || !!loadError || !driverOptions.length || !busOptions.length || !routeOptions.length"
      @click="openDialog('form')"
    >
      Добавить закрепление
    </v-btn>
    <v-btn v-if="!loadError" variant="text" color="primary" @click="selectedStatus = ''">
      Сбросить фильтры
    </v-btn>
  </div>

  <v-alert v-if="loadError" type="error" variant="tonal">
    {{ loadError }}
    <div class="mt-2">
      <v-btn variant="text" @click="loadAssignments">Повторить</v-btn>
    </div>
  </v-alert>

  <v-card v-else color="surface">
    <div class="assignment-filters pa-4">
      <v-select
        id="assignment-status-filter"
        v-model="selectedStatus"
        :items="statusOptions"
        aria-label="Статус закрепления"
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
      :items="visibleAssignments"
      :loading="loading"
      :items-per-page="-1"
      item-value="assignment.assignment_id"
      disable-sort
      hide-default-footer
      loading-text="Загрузка закреплений…"
    >
      <template #item.status="{ item }">
        <v-chip :color="item.status.color" size="small" variant="tonal">{{ item.status.title }}</v-chip>
      </template>
      <template #item.actions="{ item }">
        <v-menu>
          <template #activator="{ props }">
            <v-btn
              v-bind="props"
              :id="`assignment-actions-${item.assignment.assignment_id}`"
              variant="text"
              color="primary"
              :aria-label="`Действия: ${item.driverName}, ${item.routeName}`"
            >
              Действия
            </v-btn>
          </template>
          <v-list density="compact">
            <v-list-item title="Редактировать" @click="openDialog('form', item)" />
            <v-list-item
              v-if="item.status.value === 'current'"
              title="Завершить закрепление"
              class="text-error"
              @click="openDialog('end', item)"
            />
          </v-list>
        </v-menu>
      </template>
      <template #no-data>
        <div class="pa-4">
          <span v-if="assignments.length === 0">Закрепления не найдены.</span>
          <span v-else>По заданным условиям ничего не найдено.</span>
        </div>
      </template>
    </v-data-table>
  </v-card>

  <AssignmentFormDialog
    v-if="activeDialog === 'form'"
    :assignment="selectedRow?.assignment"
    :drivers="driverOptions"
    :buses="busOptions"
    :routes="routeOptions"
    @close="closeDialog"
    @saved="showSavedAssignment"
  />
  <AssignmentEndDialog
    v-if="activeDialog === 'end'"
    :row="selectedRow"
    @close="closeDialog"
    @saved="showSavedAssignment"
  />
</template>

<style scoped>
.assignment-filters {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr)) minmax(0, 1.4fr);
  gap: 16px;
  border-bottom: 1px solid rgb(var(--v-theme-outline));
}

@media (max-width: 760px) {
  .assignment-filters {
    grid-template-columns: 1fr;
  }
}
</style>
