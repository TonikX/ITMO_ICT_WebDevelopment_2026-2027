<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-center mb-4 ga-3">
      <div>
        <h1 class="text-h5 font-weight-bold">Персонал и кадры авиакомпаний</h1>
        <div class="text-caption text-medium-emphasis">
          Приём на работу, увольнение и учёт сотрудников компании-владельца и сторонних перевозчиков
        </div>
      </div>
      <div class="d-flex ga-2 align-center">
        <v-text-field
          v-model="search"
          label="Поиск по ФИО или паспорту"
          prepend-inner-icon="mdi-magnify"
          density="compact"
          variant="outlined"
          hide-details
          style="min-width: 240px"
          @update:model-value="loadEmployees"
        />
        <v-btn v-if="auth.isAuthenticated" color="primary" prepend-icon="mdi-account-plus" @click="dialog = true">
          Принять сотрудника
        </v-btn>
      </div>
    </div>

    <v-card elevation="2" rounded="lg">
      <v-table>
        <thead>
          <tr>
            <th>ФИО</th>
            <th>Должность</th>
            <th>Авиакомпания</th>
            <th>Возраст / Стаж</th>
            <th>Образование</th>
            <th>Паспорт</th>
            <th>Статус</th>
            <th v-if="auth.isAuthenticated">Кадровые действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="emp in employees" :key="emp.id">
            <td class="font-weight-bold">{{ emp.full_name }}</td>
            <td>{{ emp.position_display }}</td>
            <td>{{ emp.airline_name }}</td>
            <td>{{ emp.age }} лет / стаж {{ emp.experience_years }} л.</td>
            <td>{{ emp.education_display }}</td>
            <td><code>{{ emp.passport_data }}</code></td>
            <td>
              <v-chip size="small" :color="emp.is_employed ? 'success' : 'error'" variant="tonal">
                {{ emp.is_employed ? 'В штате' : `Уволен (${emp.fired_at || '—'})` }}
              </v-chip>
            </td>
            <td v-if="auth.isAuthenticated">
              <v-btn
                v-if="emp.is_employed"
                size="small"
                color="error"
                variant="tonal"
                @click="fire(emp)"
              >
                Уволить
              </v-btn>
              <v-btn
                v-else
                size="small"
                color="success"
                variant="tonal"
                @click="hire(emp)"
              >
                Восстановить
              </v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-dialog v-model="dialog" max-width="560">
      <v-card rounded="lg" class="pa-5">
        <v-card-title class="px-0">Приём нового сотрудника на работу</v-card-title>
        <v-form @submit.prevent="createEmployee">
          <v-text-field v-model="form.full_name" label="ФИО *" variant="outlined" required />
          <v-row dense>
            <v-col cols="6">
              <v-text-field v-model.number="form.age" label="Возраст *" type="number" min="18" max="80" variant="outlined" required />
            </v-col>
            <v-col cols="6">
              <v-text-field v-model.number="form.experience_years" label="Стаж (лет)" type="number" min="0" variant="outlined" required />
            </v-col>
          </v-row>
          <v-text-field v-model="form.passport_data" label="Паспортные данные *" variant="outlined" required />
          <v-select
            v-model="form.education"
            :items="educations"
            item-title="title"
            item-value="value"
            label="Образование"
            variant="outlined"
          />
          <v-select
            v-model="form.position"
            :items="positions"
            item-title="title"
            item-value="value"
            label="Должность"
            variant="outlined"
          />
          <v-select
            v-model="form.airline"
            :items="airlines"
            item-title="name"
            item-value="id"
            label="Авиакомпания"
            variant="outlined"
            required
          />
          <div class="d-flex justify-end ga-2 mt-2">
            <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
            <v-btn type="submit" color="primary">Оформить приём</v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { inject, onMounted, reactive, ref } from 'vue'
import { airportApi, extractApiError, unwrapList } from '@/api/client'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const notify = inject('notify')

const employees = ref([])
const airlines = ref([])
const search = ref('')
const dialog = ref(false)

const educations = [
  { title: 'Высшее', value: 'higher' },
  { title: 'Среднее специальное', value: 'secondary_special' },
  { title: 'Среднее', value: 'secondary' }
]
const positions = [
  { title: 'Командир корабля', value: 'commander' },
  { title: 'Второй пилот', value: 'copilot' },
  { title: 'Штурман', value: 'navigator' },
  { title: 'Стюард / стюардесса', value: 'steward' },
  { title: 'Наземный персонал', value: 'ground_staff' }
]

const form = reactive({
  full_name: '',
  age: 30,
  education: 'higher',
  experience_years: 5,
  passport_data: '',
  position: 'steward',
  airline: null
})

async function loadEmployees() {
  try {
    const { data } = await airportApi.getEmployees(search.value ? { search: search.value } : {})
    employees.value = unwrapList(data)
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function loadInit() {
  const { data } = await airportApi.getAirlines()
  airlines.value = unwrapList(data)
  if (airlines.value.length) form.airline = airlines.value[0].id
  await loadEmployees()
}

async function createEmployee() {
  try {
    await airportApi.createEmployee(form)
    form.full_name = ''
    form.passport_data = ''
    dialog.value = false
    notify('Сотрудник принят на работу')
    await loadEmployees()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function fire(emp) {
  try {
    await airportApi.fireEmployee(emp.id)
    notify(`Сотрудник ${emp.full_name} уволен`, 'warning')
    await loadEmployees()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function hire(emp) {
  try {
    await airportApi.hireEmployee(emp.id)
    notify(`Сотрудник ${emp.full_name} восстановлен в штате`)
    await loadEmployees()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

onMounted(loadInit)
</script>
