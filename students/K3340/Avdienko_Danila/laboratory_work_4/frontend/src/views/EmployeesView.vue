<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { api } from '../api'

const props = defineProps(['token'])
const employees = ref([])
const employeeId = ref(null)
const dismissedOn = ref('')
const error = ref('')

const hireForm = reactive({
  lastName: '',
  firstName: '',
  middleName: '',
  hiredOn: ''
})

const columns = [
  { title: 'Фамилия', key: 'lastName' },
  { title: 'Имя', key: 'firstName' },
  { title: 'Отчество', key: 'middleName' },
  { title: 'Принят', key: 'hiredOn' },
  { title: 'Уволен', key: 'dismissedOn' }
]

const activeEmployees = computed(() => employees.value.filter(employee => !employee.dismissedOn)) // для увольнения показываем только работающих

function fullName(employee) {
  return `${employee.lastName} ${employee.firstName} ${employee.middleName || ''}`.trim()
}

async function loadEmployees() {
  try {
    employees.value = await api('/employees', props.token)
  } catch (e) {
    error.value = e.message
  }
}

async function save(path, data) {
  error.value = ''

  try {
    await api(path, props.token, 'POST', data)
    employeeId.value = null
    await loadEmployees() // обновляем таблицу после приема или увольнения
  } catch (e) {
    error.value = e.message
  }
}

function dismiss() {
  save(`/employees/${employeeId.value}/dismiss`, { date: dismissedOn.value })
}

onMounted(loadEmployees)
</script>

<template>
  <h2>Сотрудники</h2>
  <p v-if="error">{{ error }}</p>
  <v-data-table :headers="columns" :items="employees" />

  <h3>Приём на работу</h3>
  <v-form @submit.prevent="save('/employees', hireForm)">
    <v-text-field v-model="hireForm.lastName" label="Фамилия" />
    <v-text-field v-model="hireForm.firstName" label="Имя" />
    <v-text-field v-model="hireForm.middleName" label="Отчество" />
    <v-text-field v-model="hireForm.hiredOn" label="Дата приёма" type="date" />
    <v-btn type="submit">Принять</v-btn>
  </v-form>

  <h3>Увольнение</h3>
  <v-form @submit.prevent="dismiss">
    <v-select v-model="employeeId" :items="activeEmployees" :item-title="fullName" item-value="id" label="Сотрудник" />
    <v-text-field v-model="dismissedOn" label="Дата увольнения" type="date" />
    <v-btn type="submit" :disabled="!employeeId || !dismissedOn">Уволить</v-btn>
  </v-form>
</template>