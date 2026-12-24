<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1>Сотрудники</h1>
      <v-spacer />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreate">Добавить</v-btn>
    </div>

    <v-table>
      <thead>
        <tr>
          <th>ФИО</th>
          <th>Компания</th>
          <th>Образование</th>
          <th>Стаж</th>
          <th>Статус</th>
          <th>Принят</th>
          <th>Уволен</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="e in employees" :key="e.id">
          <td>{{ e.full_name }}</td>
          <td>{{ companyName(e.company) }}</td>
          <td>{{ e.education }}</td>
          <td>{{ e.experience_years }}</td>
          <td>
            <v-chip :color="e.employment_status === 'working' ? 'green' : 'grey'" size="small">
              {{ e.employment_status === 'working' ? 'Работает' : 'Уволен' }}
            </v-chip>
          </td>
          <td>{{ e.hire_date }}</td>
          <td>{{ e.fire_date || '—' }}</td>
          <td class="text-right">
            <v-btn icon="mdi-pencil" size="small" variant="text" @click="openEdit(e)" />
            <v-btn
              v-if="e.employment_status === 'working'"
              icon="mdi-account-remove"
              size="small"
              variant="text"
              color="orange"
              title="Уволить"
              @click="fire(e)"
            />
            <v-btn icon="mdi-delete" size="small" variant="text" color="red" @click="remove(e)" />
          </td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="600">
      <v-card>
        <v-card-title>{{ editing ? 'Редактировать сотрудника' : 'Новый сотрудник' }}</v-card-title>
        <v-card-text>
          <v-text-field label="ФИО" v-model="form.full_name" />
          <v-text-field label="Дата рождения" type="date" v-model="form.birth_date" />
          <v-text-field label="Образование" v-model="form.education" />
          <v-text-field label="Стаж (лет)" type="number" v-model.number="form.experience_years" />
          <v-text-field label="Паспорт" v-model="form.passport_data" />
          <v-select
            label="Компания"
            v-model="form.company"
            :items="companies"
            item-title="name"
            item-value="id"
          />
          <v-select
            label="Статус"
            v-model="form.employment_status"
            :items="[
              { title: 'Работает', value: 'working' },
              { title: 'Уволен', value: 'fired' },
            ]"
          />
          <v-text-field label="Дата приёма" type="date" v-model="form.hire_date" />
          <v-text-field label="Дата увольнения" type="date" v-model="form.fire_date" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import http from '@/api/http'

const employees = ref([])
const companies = ref([])

const dialog = ref(false)
const editing = ref(null)
const form = ref({})

function today() {
  return new Date().toISOString().slice(0, 10)
}

function emptyForm() {
  return {
    full_name: '',
    birth_date: '',
    education: '',
    experience_years: 0,
    passport_data: '',
    company: null,
    employment_status: 'working',
    hire_date: today(),
    fire_date: null,
  }
}

function companyName(id) {
  return companies.value.find((c) => c.id === id)?.name || id
}

async function load() {
  const [e, c] = await Promise.all([
    http.get('/api/airport/employees/'),
    http.get('/api/airport/companies/'),
  ])
  employees.value = e.data
  companies.value = c.data
}

function openCreate() {
  editing.value = null
  form.value = emptyForm()
  dialog.value = true
}

function openEdit(e) {
  editing.value = e
  form.value = { ...e }
  dialog.value = true
}

async function save() {
  try {
    if (editing.value) {
      await http.put(`/api/airport/employees/${editing.value.id}/`, form.value)
    } else {
      await http.post('/api/airport/employees/', form.value)
    }
    dialog.value = false
    await load()
  } catch (err) {
    alert('Ошибка: ' + JSON.stringify(err.response?.data || err.message))
  }
}

async function fire(e) {
  if (!confirm(`Уволить ${e.full_name}?`)) return
  try {
    await http.patch(`/api/airport/employees/${e.id}/`, {
      employment_status: 'fired',
      fire_date: today(),
    })
    await load()
  } catch (err) {
    alert('Ошибка: ' + JSON.stringify(err.response?.data || err.message))
  }
}

async function remove(e) {
  if (!confirm(`Удалить сотрудника ${e.full_name}?`)) return
  try {
    await http.delete(`/api/airport/employees/${e.id}/`)
    await load()
  } catch (err) {
    alert('Ошибка: ' + JSON.stringify(err.response?.data || err.message))
  }
}

onMounted(load)
</script>