<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'
import GuestCleaners from './GuestCleaners.vue'

const props = defineProps(['token'])
const employees = ref([])
const schedules = ref([])
const employeeId = ref(null)
const weekday = ref(null)
const floorNumber = ref('')
const validFrom = ref('')
const error = ref('')

const weekdays = [
  { title: 'Понедельник', value: 1 },
  { title: 'Вторник', value: 2 },
  { title: 'Среда', value: 3 },
  { title: 'Четверг', value: 4 },
  { title: 'Пятница', value: 5 },
  { title: 'Суббота', value: 6 },
  { title: 'Воскресенье', value: 7 }
]

const columns = [
  { title: 'День недели', key: 'weekdayName' },
  { title: 'Этаж', key: 'floorNumber' },
  { title: 'С даты', key: 'validFrom' },
  { title: 'По дату', key: 'validTo' }
]

function fullName(employee) {
  return `${employee.lastName} ${employee.firstName} ${employee.middleName || ''}`.trim()
}

onMounted(async () => {
  try {
    employees.value = await api('/employees', props.token)
  } catch (e) {
    error.value = e.message
  }
})

async function loadSchedule(id) {
  error.value = ''
  schedules.value = []

  try {
    const rows = await api(`/employees/${id}/schedule`, props.token)
    for (const row of rows) {
      row.weekdayName = weekdays[row.weekday - 1].title // показываем название дня вместо числа
    }
    schedules.value = rows
  } catch (e) {
    error.value = e.message
  }
}

async function saveSchedule() {
  error.value = ''

  try {
    await api(`/employees/${employeeId.value}/schedule`, props.token, 'PATCH', {
      weekday: weekday.value,
      floorNumber: Number(floorNumber.value),
      validFrom: validFrom.value
    })
    await loadSchedule(employeeId.value) // обновляем таблицу после сохранения
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <h2>Уборка номеров</h2>

  <v-select
      v-model="employeeId"
      :items="employees"
      :item-title="fullName"
      item-value="id"
      label="Сотрудник"
      @update:model-value="loadSchedule"
  />

  <p v-if="error">{{ error }}</p>

  <template v-if="employeeId">
    <v-data-table :headers="columns" :items="schedules" />

    <h3>Изменить расписание</h3>
    <v-form @submit.prevent="saveSchedule">
      <v-select v-model="weekday" :items="weekdays" label="День недели" />
      <v-text-field v-model="floorNumber" label="Этаж" type="number" />
      <v-text-field v-model="validFrom" label="Действует с" type="date" />
      <v-btn type="submit" :disabled="!weekday || floorNumber === '' || !validFrom">Сохранить</v-btn>
    </v-form>
  </template>
  <GuestCleaners :token="props.token" :weekdays="weekdays" />
</template>