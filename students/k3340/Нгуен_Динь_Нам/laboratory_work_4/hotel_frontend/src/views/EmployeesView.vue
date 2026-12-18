<template>
  <v-container>
    <h1 class="mb-5">Сотрудники</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="message" type="success" class="mb-4">
      {{ message }}
    </v-alert>

    <v-btn color="primary" class="mb-4" @click="openForm">
      Принять сотрудника
    </v-btn>

    <v-progress-linear v-if="loading" indeterminate />

    <!-- Список сотрудников -->
    <v-card class="mb-5">
      <v-table>
        <thead>
          <tr>
            <th>Фамилия</th>
            <th>Имя</th>
            <th>Отчество</th>
            <th>Дата приёма</th>
            <th>Дата увольнения</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="employee in employees" :key="employee.id">
            <td>{{ employee.last_name }}</td>
            <td>{{ employee.first_name }}</td>
            <td>{{ employee.patronymic }}</td>
            <td>{{ employee.hire_date }}</td>
            <td>{{ employee.dismissal_date || '—' }}</td>

            <td>
              <v-btn
                v-if="!employee.dismissal_date"
                color="error"
                variant="text"
                @click="selectEmployee(employee)"
              >
                Уволить
              </v-btn>
            </td>
          </tr>

          <tr v-if="!loading && employees.length === 0">
            <td colspan="6">Сотрудники отсутствуют</td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <!-- Приём сотрудника -->
    <v-card v-if="showForm" class="pa-6 mb-5" max-width="650">
      <h2 class="mb-4">Приём сотрудника</h2>

      <v-form @submit.prevent="hireEmployee">
        <v-text-field
          v-model="form.last_name"
          label="Фамилия"
          variant="outlined"
        />

        <v-text-field
          v-model="form.first_name"
          label="Имя"
          variant="outlined"
        />

        <v-text-field
          v-model="form.patronymic"
          label="Отчество"
          variant="outlined"
        />

        <v-text-field
          v-model="form.hire_date"
          label="Дата приёма"
          type="date"
          variant="outlined"
        />

        <v-btn
          type="submit"
          color="primary"
          :loading="saving"
          class="mr-3"
        >
          Сохранить
        </v-btn>

        <v-btn variant="text" @click="showForm = false">
          Отмена
        </v-btn>
      </v-form>
    </v-card>

    <!-- Увольнение сотрудника -->
    <v-card v-if="selectedEmployee" class="pa-6" max-width="650">
      <h2 class="mb-4">Увольнение сотрудника</h2>

      <p class="mb-4">
        {{ selectedEmployee.last_name }}
        {{ selectedEmployee.first_name }}
        {{ selectedEmployee.patronymic }}
      </p>

      <v-form @submit.prevent="dismissEmployee">
        <v-text-field
          v-model="dismissalDate"
          label="Дата увольнения"
          type="date"
          variant="outlined"
        />

        <v-btn
          type="submit"
          color="error"
          :loading="saving"
          class="mr-3"
        >
          Подтвердить увольнение
        </v-btn>

        <v-btn variant="text" @click="selectedEmployee = null">
          Отмена
        </v-btn>
      </v-form>
    </v-card>
  </v-container>
</template>

<script>
import api from '../services/api'

export default {
  data() {
    return {
      employees: [],
      form: {
        last_name: '',
        first_name: '',
        patronymic: '',
        hire_date: '',
      },
      selectedEmployee: null,
      dismissalDate: '',
      showForm: false,
      loading: false,
      saving: false,
      error: '',
      message: '',
    }
  },

  mounted() {
    this.loadEmployees()
  },

  methods: {
    async loadEmployees() {
      this.loading = true

      try {
        const response = await api.get('/api/employees/')
        this.employees = response.data
      } catch {
        this.error = 'Не удалось загрузить список сотрудников'
      } finally {
        this.loading = false
      }
    },

    openForm() {
      this.form = {
        last_name: '',
        first_name: '',
        patronymic: '',
        hire_date: '',
      }

      this.showForm = true
      this.selectedEmployee = null
      this.error = ''
      this.message = ''
    },

    async hireEmployee() {
      this.error = ''
      this.message = ''

      if (
        !this.form.last_name.trim() ||
        !this.form.first_name.trim() ||
        !this.form.hire_date
      ) {
        this.error = 'Заполните обязательные поля'
        return
      }

      this.saving = true

      try {
        await api.post('/api/employees/', this.form)

        this.message = 'Сотрудник успешно принят'
        this.showForm = false

        await this.loadEmployees()
      } catch (error) {
        this.showError(error)
      } finally {
        this.saving = false
      }
    },

    selectEmployee(employee) {
      this.selectedEmployee = employee
      this.dismissalDate = ''
      this.showForm = false
      this.error = ''
      this.message = ''
    },

    async dismissEmployee() {
      this.error = ''
      this.message = ''

      if (!this.dismissalDate) {
        this.error = 'Укажите дату увольнения'
        return
      }

      if (this.dismissalDate < this.selectedEmployee.hire_date) {
        this.error = 'Дата увольнения не может быть раньше даты приёма'
        return
      }

      this.saving = true

      try {
        await api.patch(
          `/api/employees/${this.selectedEmployee.id}/`,
          {
            dismissal_date: this.dismissalDate,
          }
        )

        this.message = 'Дата увольнения успешно сохранена'
        this.selectedEmployee = null

        await this.loadEmployees()
      } catch (error) {
        this.showError(error)
      } finally {
        this.saving = false
      }
    },

    showError(error) {
      const data = error.response?.data

      this.error = data
        ? Object.values(data).flat().join(' ')
        : 'Не удалось выполнить операцию'
    },
  },
}
</script>