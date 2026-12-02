
<template>
  <v-container>
    <h1 class="mb-5">Управление сотрудниками</h1>

    <v-btn color="primary" class="mb-5" @click="openAddForm">
      Добавить сотрудника
    </v-btn>

    <v-card v-if="showForm" class="pa-4 mb-5">
      <h2 class="mb-3">
        {{ editingId ? 'Изменить сотрудника' : 'Новый сотрудник' }}
      </h2>

      <v-text-field
        label="ФИО"
        v-model="form.full_name"
        variant="outlined"
      />

      <v-text-field
        label="Дата рождения"
        v-model="form.birth_date"
        type="date"
        variant="outlined"
      />

      <v-text-field
        label="Образование"
        v-model="form.education"
        variant="outlined"
      />

      <v-text-field
        label="Стаж работы (лет)"
        v-model.number="form.work_experience"
        type="number"
        variant="outlined"
      />

      <v-text-field
        label="Номер паспорта"
        v-model="form.passport"
        variant="outlined"
      />

      <v-select
        label="Компания"
        v-model="form.company"
        :items="companies"
        item-title="company_name"
        item-value="company_id"
        variant="outlined"
      />

      <v-text-field
        label="Дата приёма на работу"
        v-model="form.start_date"
        type="date"
        variant="outlined"
      />

      <v-text-field
        label="Дата увольнения"
        v-model="form.end_date"
        type="date"
        variant="outlined"
      />

      <v-btn color="primary" class="mr-2" @click="saveEmployee">
        Сохранить
      </v-btn>

      <v-btn color="grey" variant="outlined" @click="closeForm">
        Отмена
      </v-btn>
    </v-card>

    <p v-if="loading">Загрузка данных...</p>

    <p v-if="errorMessage" class="text-error mb-3">
      {{ errorMessage }}
    </p>

    <v-table v-if="!loading">
      <thead>
        <tr>
          <th>ФИО</th>
          <th>Образование</th>
          <th>Стаж</th>
          <th>Компания</th>
          <th>Дата приёма</th>
          <th>Дата увольнения</th>
          <th>Действия</th>
        </tr>
      </thead>

      <tbody>
        <tr
          v-for="employee in employees"
          :key="employee.employee_id"
        >
          <td>{{ employee.full_name }}</td>
          <td>{{ employee.education }}</td>
          <td>{{ employee.work_experience }} лет</td>
          <td>{{ getCompanyName(employee.company) }}</td>
          <td>{{ employee.start_date || '—' }}</td>
          <td>{{ employee.end_date || '—' }}</td>

          <td>
            <v-btn
              icon="mdi-pencil"
              color="primary"
              size="small"
              variant="text"
              @click="editEmployee(employee)"
            />

            <v-btn
              icon="mdi-delete"
              color="error"
              size="small"
              variant="text"
              @click="deleteEmployee(employee.employee_id)"
            />
          </td>
        </tr>

        <tr v-if="employees.length === 0">
          <td colspan="7">Сотрудников пока нет</td>
        </tr>
      </tbody>
    </v-table>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api/axios'

const employees = ref([])
const companies = ref([])

const showForm = ref(false)
const loading = ref(false)
const errorMessage = ref('')
const editingId = ref(null)

const form = ref({
  full_name: '',
  birth_date: '',
  education: '',
  work_experience: 0,
  passport: '',
  company: null,
  start_date: '',
  end_date: ''
})

// Загружаем сотрудников и компании
async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [employeesResponse, companiesResponse] =
      await Promise.all([
        api.get('employees/'),
        api.get('companies/')
      ])

    employees.value = employeesResponse.data
    companies.value = companiesResponse.data

  } catch (error) {
    console.error('Ошибка загрузки:', error)
    errorMessage.value = 'Не удалось загрузить сотрудников'
  } finally {
    loading.value = false
  }
}

// Получаем название компании по ID
function getCompanyName(companyId) {
  const company = companies.value.find(
    item => item.company_id === companyId
  )

  return company ? company.company_name : '—'
}

// Открываем форму добавления
function openAddForm() {
  editingId.value = null

  form.value = {
    full_name: '',
    birth_date: '',
    education: '',
    work_experience: 0,
    passport: '',
    company: null,
    start_date: '',
    end_date: ''
  }

  errorMessage.value = ''
  showForm.value = true
}

// Открываем форму редактирования
function editEmployee(employee) {
  editingId.value = employee.employee_id

  form.value = {
    full_name: employee.full_name,
    birth_date: employee.birth_date
      ? employee.birth_date.slice(0, 10)
      : '',
    education: employee.education || '',
    work_experience: employee.work_experience || 0,
    passport: employee.passport || '',
    company: employee.company,
    start_date: employee.start_date || '',
    end_date: employee.end_date || ''
  }

  errorMessage.value = ''
  showForm.value = true
}

// Сохраняем сотрудника
async function saveEmployee() {
  if (
    !form.value.full_name ||
    !form.value.company ||
    !form.value.start_date
  ) {
    errorMessage.value =
      'Заполните ФИО, компанию и дату приёма на работу'
    return
  }

  const data = {
    full_name: form.value.full_name,
    birth_date: form.value.birth_date
      ? `${form.value.birth_date}T00:00:00Z`
      : null,
    education: form.value.education,
    work_experience: form.value.work_experience,
    passport: form.value.passport,
    company: form.value.company,
    start_date: form.value.start_date,
    end_date: form.value.end_date || null
  }

  errorMessage.value = ''

  try {
    if (editingId.value) {
      await api.put(
        `employees/update_delete/${editingId.value}/`,
        data
      )
    } else {
      await api.post('employees/create/', data)
    }

    await loadData()
    closeForm()

  } catch (error) {
    console.error('Ошибка сохранения:', error)
    errorMessage.value =
      'Не удалось сохранить сотрудника. Проверьте данные.'
  }
}

// Удаляем сотрудника
async function deleteEmployee(id) {
  const confirmed = window.confirm(
    'Вы действительно хотите удалить сотрудника?'
  )

  if (!confirmed) return

  errorMessage.value = ''

  try {
    await api.delete(`employees/update_delete/${id}/`)
    await loadData()

  } catch (error) {
    console.error('Ошибка удаления:', error)
    errorMessage.value = 'Не удалось удалить сотрудника'
  }
}

// Закрываем форму
function closeForm() {
  showForm.value = false
  editingId.value = null
}

onMounted(() => {
  loadData()
})
</script>
