<template>
  <v-container>
    <h1 class="mb-5">Управление самолетами</h1>

    <v-btn color="primary" class="mb-5" @click="openForm()">Добавить самолет</v-btn>

    <v-card v-if="showForm" class="pa-4 mb-5">
      <h2 class="mb-3">{{ form.aircraft_id ? 'Изменить самолет' : 'Новый самолет' }}</h2>

      <v-defaults-provider :defaults="{ VTextField: { variant: 'outlined' }, VSelect: { variant: 'outlined' } }">
        <v-text-field label="Номер борта" v-model="form.aircraft_register_number" />
        <v-select
          label="Тип самолета"
          v-model="form.aircraft_type"
          :items="aircraftTypes"
          item-title="model"
          item-value="aircraft_type_id"
        />
        <v-text-field label="Количество мест" v-model.number="form.seat_count" type="number" />
        <v-select
          label="Авиакомпания"
          v-model="form.company"
          :items="companies"
          item-title="company_name"
          item-value="company_id"
        />
        <v-select
          label="Техническое состояние"
          v-model="form.technical_status"
          :items="['исправно', 'на обслуживании', 'неисправно']"
        />
      </v-defaults-provider>

      <v-btn color="primary" class="mr-2" @click="saveAircraft">Сохранить</v-btn>
      <v-btn color="grey" variant="outlined" @click="showForm = false">Отмена</v-btn>
    </v-card>

    <p v-if="loading">Загрузка данных...</p>
    <p v-if="errorMessage" class="text-error mb-3">{{ errorMessage }}</p>

    <v-table v-if="!loading">
      <thead>
        <tr>
          <th>Номер борта</th>
          <th>Авиакомпания</th>
          <th>Модель самолета</th>
          <th>Количество мест</th>
          <th>Техническое состояние</th>
          <th>Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in aircraftList" :key="item.aircraft_id">
          <td>{{ item.aircraft_register_number }}</td>
          <td>{{ findName(companies, 'company_id', item.company, 'company_name') }}</td>
          <td>{{ findName(aircraftTypes, 'aircraft_type_id', item.aircraft_type, 'model') }}</td>
          <td>{{ item.seat_count }}</td>
          <td>{{ item.technical_status }}</td>
          <td>
            <v-btn icon="mdi-pencil" color="primary" size="small" variant="text" @click="openForm(item)" />
            <v-btn icon="mdi-delete" color="error" size="small" variant="text" @click="deleteAircraft(item.aircraft_id)" />
          </td>
        </tr>
        <tr v-if="!aircraftList.length">
          <td colspan="6">Самолетов пока нет</td>
        </tr>
      </tbody>
    </v-table>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api/axios'

const emptyForm = () => ({
  aircraft_id: null,
  aircraft_register_number: '',
  aircraft_type: null,
  seat_count: null,
  company: null,
  technical_status: ''
})

const showForm = ref(false)
const loading = ref(false)
const errorMessage = ref('')
const aircraftList = ref([])
const companies = ref([])
const aircraftTypes = ref([])
const form = ref(emptyForm())

// Универсальный поиск названия по ID для справочников
const findName = (list, idKey, id, nameKey) =>
  list.find(el => el[idKey] === id)?.[nameKey] || 'Неизвестно'

async function loadData() {
  loading.value = true
  errorMessage.value = ''
  try {
    const [aircraftRes, companiesRes, typesRes] = await Promise.all([
      api.get('aircrafts/'),
      api.get('companies/'),
      api.get('aircraft/type/create/')
    ])
    aircraftList.value = aircraftRes.data
    companies.value = companiesRes.data
    aircraftTypes.value = typesRes.data
  } catch {
    errorMessage.value = 'Не удалось загрузить данные'
  } finally {
    loading.value = false
  }
}

function openForm(item = null) {
  errorMessage.value = ''
  form.value = item ? { ...item } : emptyForm()
  showForm.value = true
}

async function saveAircraft() {
  const { aircraft_id, ...payload } = form.value

  if (Object.values(payload).some(val => !val)) {
    errorMessage.value = 'Заполните все поля'
    return
  }

  try {
    if (aircraft_id) {
      await api.put(`aircrafts/update/${aircraft_id}/`, payload)
    } else {
      await api.post('aircrafts/create/', payload)
    }
    showForm.value = false
    await loadData()
  } catch {
    errorMessage.value = 'Не удалось сохранить самолет. Проверьте данные.'
  }
}

async function deleteAircraft(id) {
  if (!confirm('Вы действительно хотите удалить этот самолет?')) return

  try {
    await api.delete(`aircrafts/delete/${id}/`)
    await loadData()
  } catch {
    errorMessage.value = 'Не удалось удалить самолет'
  }
}

onMounted(loadData)
</script>
