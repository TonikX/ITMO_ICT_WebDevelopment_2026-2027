<template>
  <v-container>
    <h1 class="mb-5">График уборки</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="message" type="success" class="mb-4">
      {{ message }}
    </v-alert>

    <v-btn color="primary" class="mb-4" @click="addSchedule">
      Добавить график
    </v-btn>

    <v-progress-linear v-if="loading" indeterminate />

    <!-- График уборки -->
    <v-card class="mb-5">
      <v-table>
        <thead>
          <tr>
            <th>Сотрудник</th>
            <th>Этаж</th>
            <th>День недели</th>
            <th>Дата начала</th>
            <th>Дата окончания</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="schedule in schedules" :key="schedule.id">
            <td>{{ getEmployeeName(schedule.employee) }}</td>
            <td>{{ getFloorNumber(schedule.floor) }}</td>
            <td>{{ getWeekday(schedule.weekday) }}</td>
            <td>{{ schedule.valid_from }}</td>
            <td>{{ schedule.valid_to || 'Бессрочно' }}</td>

            <td>
              <v-btn
                color="primary"
                variant="text"
                @click="editSchedule(schedule)"
              >
                Редактировать
              </v-btn>
            </td>
          </tr>

          <tr v-if="!loading && schedules.length === 0">
            <td colspan="6">График уборки отсутствует</td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <!-- Добавление и редактирование -->
    <v-card v-if="showForm" class="pa-6" max-width="650">
      <h2 class="mb-4">
        {{ editingId ? 'Редактирование графика' : 'Добавление графика' }}
      </h2>

      <v-form @submit.prevent="saveSchedule">
        <v-select
          v-model="form.employee"
          :items="employeeOptions"
          item-title="name"
          item-value="id"
          label="Сотрудник"
          variant="outlined"
        />

        <v-select
          v-model="form.floor"
          :items="floors"
          item-title="number"
          item-value="id"
          label="Этаж"
          variant="outlined"
        />

        <v-select
          v-model="form.weekday"
          :items="weekdays"
          item-title="name"
          item-value="id"
          label="День недели"
          variant="outlined"
        />

        <v-text-field
          v-model="form.valid_from"
          label="Дата начала"
          type="date"
          variant="outlined"
        />

        <v-text-field
          v-model="form.valid_to"
          label="Дата окончания (необязательно)"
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
  </v-container>
</template>

<script>
import api from '../services/api'

function emptyForm() {
  return {
    employee: null,
    floor: null,
    weekday: null,
    valid_from: '',
    valid_to: '',
  }
}

export default {
  data() {
    return {
      schedules: [],
      employees: [],
      floors: [],
      weekdays: [
        { id: 1, name: 'Понедельник' },
        { id: 2, name: 'Вторник' },
        { id: 3, name: 'Среда' },
        { id: 4, name: 'Четверг' },
        { id: 5, name: 'Пятница' },
        { id: 6, name: 'Суббота' },
        { id: 7, name: 'Воскресенье' },
      ],
      form: emptyForm(),
      editingId: null,
      showForm: false,
      loading: false,
      saving: false,
      error: '',
      message: '',
    }
  },

  computed: {
    employeeOptions() {
      return this.employees.map(employee => ({
        id: employee.id,
        name: [
          employee.last_name,
          employee.first_name,
          employee.patronymic,
        ].filter(Boolean).join(' '),
      }))
    },
  },

  mounted() {
    this.loadData()
  },

  methods: {
    async loadData() {
      this.loading = true

      try {
        const [schedules, employees, floors] = await Promise.all([
          api.get('/api/cleaning-schedules/'),
          api.get('/api/employees/'),
          api.get('/api/floors/'),
        ])

        this.schedules = schedules.data
        this.employees = employees.data
        this.floors = floors.data
      } catch {
        this.error = 'Не удалось загрузить график уборки'
      } finally {
        this.loading = false
      }
    },

    getEmployeeName(id) {
      const employee = this.employeeOptions.find(
        item => item.id === id
      )

      return employee ? employee.name : id
    },

    getFloorNumber(id) {
      const floor = this.floors.find(item => item.id === id)
      return floor ? floor.number : id
    },

    getWeekday(id) {
      const day = this.weekdays.find(item => item.id === id)
      return day ? day.name : id
    },

    addSchedule() {
      this.editingId = null
      this.form = emptyForm()
      this.showForm = true
      this.error = ''
      this.message = ''
    },

    editSchedule(schedule) {
      this.editingId = schedule.id

      this.form = {
        employee: schedule.employee,
        floor: schedule.floor,
        weekday: schedule.weekday,
        valid_from: schedule.valid_from,
        valid_to: schedule.valid_to || '',
      }

      this.showForm = true
      this.error = ''
      this.message = ''
    },

    async saveSchedule() {
      this.error = ''
      this.message = ''

      if (
        !this.form.employee ||
        !this.form.floor ||
        !this.form.weekday ||
        !this.form.valid_from
      ) {
        this.error = 'Заполните обязательные поля'
        return
      }

      if (
        this.form.valid_to &&
        this.form.valid_to < this.form.valid_from
      ) {
        this.error = 'Дата окончания не может быть раньше даты начала'
        return
      }

      this.saving = true

      const data = {
        ...this.form,
        valid_to: this.form.valid_to || null,
      }

      try {
        if (this.editingId) {
          await api.patch(
            `/api/cleaning-schedules/${this.editingId}/`,
            data
          )

          this.message = 'График уборки обновлён'
        } else {
          await api.post('/api/cleaning-schedules/', data)

          this.message = 'График уборки успешно добавлен'
        }

        this.showForm = false

        await this.loadData()
      } catch (error) {
        const response = error.response?.data

        this.error = response
          ? Object.values(response).flat().join(' ')
          : 'Не удалось сохранить график уборки'
      } finally {
        this.saving = false
      }
    },
  },
}
</script>