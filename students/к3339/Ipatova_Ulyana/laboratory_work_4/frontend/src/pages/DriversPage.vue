<script setup>
import { computed, onMounted, ref } from 'vue'
import apiClient from '../api/client.js'
import DriverDetailsDialog from '../components/DriverDetailsDialog.vue'
import DriverDismissDialog from '../components/DriverDismissDialog.vue'
import DriverFormDialog from '../components/DriverFormDialog.vue'
import { displayDate, displaySalary, driverClassName, employmentStatus, fullName, todayInMoscow } from '../utils/driverDisplay.js'

const drivers = ref([])
const classes = ref([])
const loading = ref(true)
const loadError = ref('')
const today = ref(todayInMoscow())
const search = ref('')
const selectedClass = ref('')
const selectedStatus = ref('')
const detailsId = ref(null)
const formOpen = ref(false)
const editingDriver = ref(null)
const dismissingDriver = ref(null)

const headers = [
  { title: 'ФИО', key: 'name' },
  { title: 'Класс', key: 'className' },
  { title: 'Трудоустройство', key: 'employment' },
  { title: 'Общий стаж', key: 'experience' },
  { title: 'Оклад', key: 'salary' },
  { title: 'Статус', key: 'status' },
  { title: 'Действия', key: 'actions', align: 'end' },
]

const statusOptions = [
  { title: 'Все водители', value: '' },
  { title: 'Работает', value: 'working' },
  { title: 'Уволен', value: 'dismissed' },
]

const classOptions = computed(function buildClassOptions() {
  const options = [{ title: 'Все классы', value: '' }]
  for (const driverClass of classes.value) {
    options.push({ title: driverClass.class_name, value: driverClass.class_id })
  }
  return options
})

const visibleDrivers = computed(function filterDrivers() {
  const query = search.value.trim().toLowerCase()
  const rows = []

  for (const driver of drivers.value) {
    const name = fullName(driver)
    if (!name.toLowerCase().includes(query)) {
      continue
    }
    if (selectedClass.value !== '' && driver.driver_class !== selectedClass.value) {
      continue
    }

    const status = employmentStatus(driver, today.value)
    if (selectedStatus.value !== '' && status.value !== selectedStatus.value) {
      continue
    }

    rows.push({
      driver,
      name,
      status,
      className: driverClassName(classes.value, driver.driver_class),
      employment: displayDate(driver.employment_date),
      experience: `${driver.total_experience_months} мес.`,
      salary: displaySalary(driver.monthly_salary),
    })
  }
  return rows
})

async function loadDrivers() {
  loading.value = true
  loadError.value = ''

  try {
    const responses = await Promise.all([
      apiClient.get('/api/drivers/'),
      apiClient.get('/api/driver-classes/'),
    ])
    drivers.value = responses[0].data
    classes.value = responses[1].data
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

function openDriverForm(driver) {
  editingDriver.value = driver
  formOpen.value = true
}

function closeDriverDialog() {
  const driverId = detailsId.value ?? editingDriver.value?.driver_id ?? dismissingDriver.value?.driver_id
  const buttonId = driverId ? `driver-actions-${driverId}` : 'add-driver'
  detailsId.value = null
  editingDriver.value = null
  dismissingDriver.value = null
  formOpen.value = false

  const button = document.getElementById(buttonId)
  if (button && !button.disabled) {
    button.focus()
  } else {
    document.getElementById('driver-search')?.focus()
  }
}

function resetFilters() {
  search.value = ''
  selectedClass.value = ''
  selectedStatus.value = ''
}

onMounted(loadDrivers)
</script>

<template>
  <div class="d-flex flex-column align-end ga-2 mb-4">
    <v-btn id="add-driver" color="primary" :disabled="loading || !!loadError || classes.length === 0" @click="openDriverForm(null)">
      Добавить водителя
    </v-btn>
    <v-btn v-if="!loadError" variant="text" color="primary" @click="resetFilters">
      Сбросить фильтры
    </v-btn>
  </div>

  <v-alert v-if="loadError" type="error" variant="tonal">
    {{ loadError }}
    <div class="mt-2">
      <v-btn variant="text" @click="loadDrivers">Повторить</v-btn>
    </div>
  </v-alert>

  <v-card v-else color="surface">
    <div class="driver-filters pa-4">
      <v-text-field id="driver-search" v-model="search" label="Поиск по ФИО" density="comfortable" hide-details />
      <v-select
        v-model="selectedClass"
        :items="classOptions"
        aria-label="Класс водителя"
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
        aria-label="Статус трудоустройства"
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
      :items="visibleDrivers"
      :loading="loading"
      :items-per-page="-1"
      item-value="driver.driver_id"
      disable-sort
      hide-default-footer
      loading-text="Загрузка водителей…"
    >
      <template #item.status="{ item }">
        <v-chip :color="item.status.color" size="small" variant="tonal">{{ item.status.label }}</v-chip>
      </template>
      <template #item.actions="{ item }">
        <v-menu>
          <template #activator="{ props }">
            <v-btn
              v-bind="props"
              :id="`driver-actions-${item.driver.driver_id}`"
              variant="text"
              color="primary"
              :aria-label="`Действия: ${item.name}`"
            >
              Действия
            </v-btn>
          </template>
          <v-list density="compact">
            <v-list-item title="Подробнее" @click="detailsId = item.driver.driver_id" />
            <v-list-item title="Редактировать" @click="openDriverForm(item.driver)" />
            <v-list-item
              v-if="item.status.value === 'working' || item.driver.dismissal_date"
              :title="item.driver.dismissal_date ? 'Изменить дату увольнения' : 'Оформить увольнение'"
              class="text-error"
              @click="dismissingDriver = item.driver"
            />
          </v-list>
        </v-menu>
      </template>
      <template #no-data>
        <div class="pa-4">
          <span v-if="drivers.length === 0">Водители не найдены.</span>
          <span v-else>По заданным условиям ничего не найдено.</span>
        </div>
      </template>
    </v-data-table>
  </v-card>

  <DriverDetailsDialog
    v-if="detailsId !== null"
    :driver-id="detailsId"
    :classes="classes"
    @close="closeDriverDialog"
  />
  <DriverFormDialog
    v-if="formOpen"
    :driver="editingDriver"
    :classes="classes"
    @close="closeDriverDialog"
    @saved="loadDrivers"
  />
  <DriverDismissDialog
    v-if="dismissingDriver"
    :driver="dismissingDriver"
    @close="closeDriverDialog"
    @saved="loadDrivers"
  />
</template>

<style scoped>
.driver-filters {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) repeat(2, minmax(0, 1fr));
  gap: 16px;
  border-bottom: 1px solid rgb(var(--v-theme-outline));
}

@media (max-width: 760px) {
  .driver-filters {
    grid-template-columns: 1fr;
  }
}
</style>
