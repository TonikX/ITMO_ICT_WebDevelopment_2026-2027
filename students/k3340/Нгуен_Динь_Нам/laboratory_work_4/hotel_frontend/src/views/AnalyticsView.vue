<template>
  <v-container>
    <h1 class="mb-5">Аналитика</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <!-- Параметры запроса -->
    <v-card class="pa-6 mb-5" max-width="800">
      <v-form @submit.prevent="runReport" :disabled="loading">
        <v-select
          v-model="reportType"
          :items="reportTypes"
          item-title="name"
          item-value="id"
          label="Тип запроса"
          variant="outlined"
        />

        <v-select
          v-if="reportType === 'room-clients'"
          v-model="form.room"
          :items="rooms"
          item-title="number"
          item-value="number"
          label="Номер"
          variant="outlined"
        />

        <v-text-field
          v-if="reportType === 'clients-by-city'"
          v-model="form.city"
          label="Город"
          variant="outlined"
        />

        <v-select
          v-if="needsClient"
          v-model="form.client_id"
          :items="clientOptions"
          item-title="name"
          item-value="id"
          label="Клиент"
          variant="outlined"
        />

        <template v-if="needsPeriod">
          <v-text-field
            v-model="form.date_from"
            label="Дата начала"
            type="date"
            variant="outlined"
          />

          <v-text-field
            v-model="form.date_to"
            label="Дата окончания"
            type="date"
            variant="outlined"
          />
        </template>

        <v-select
          v-if="reportType === 'cleaners'"
          v-model="form.weekday"
          :items="weekdays"
          item-title="name"
          item-value="id"
          label="День недели"
          variant="outlined"
        />

        <v-btn
          type="submit"
          color="primary"
          :loading="loading"
        >
          Выполнить запрос
        </v-btn>
      </v-form>
    </v-card>

    <!-- Результат запроса -->
    <v-card v-if="result" class="pa-5">
      <h2 class="mb-4">Результат запроса</h2>

      <p class="mb-4">Найдено: {{ result.count }}</p>

      <!-- Список клиентов -->
      <v-table v-if="reportType !== 'cleaners'">
        <thead>
          <tr>
            <th>Фамилия</th>
            <th>Имя</th>
            <th>Отчество</th>
            <th>Город</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="client in result.clients" :key="client.id">
            <td>{{ client.last_name }}</td>
            <td>{{ client.first_name }}</td>
            <td>{{ client.patronymic }}</td>
            <td>{{ client.city }}</td>
          </tr>

          <tr v-if="result.clients.length === 0">
            <td colspan="4">Клиенты не найдены</td>
          </tr>
        </tbody>
      </v-table>

      <!-- Сотрудники, выполняющие уборку -->
      <v-table v-else>
        <thead>
          <tr>
            <th>Сотрудник</th>
            <th>Номер</th>
            <th>Этаж</th>
            <th>Дата уборки</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="(assignment, index) in result.assignments"
            :key="index"
          >
            <td>{{ getEmployeeName(assignment.employee_id) }}</td>
            <td>{{ assignment.room }}</td>
            <td>{{ assignment.floor }}</td>
            <td>{{ assignment.first_matching_date }}</td>
          </tr>

          <tr v-if="result.assignments.length === 0">
            <td colspan="4">Сотрудники не найдены</td>
          </tr>
        </tbody>
      </v-table>
    </v-card>
  </v-container>
</template>

<script>
import api from '../services/api'

export default {
  data() {
    return {
      rooms: [],
      clients: [],
      reportType: 'room-clients',

      reportTypes: [
        {
          id: 'room-clients',
          name: 'Клиенты номера за период',
        },
        {
          id: 'clients-by-city',
          name: 'Клиенты по городу',
        },
        {
          id: 'cleaners',
          name: 'Сотрудники, выполняющие уборку',
        },
        {
          id: 'same-period-clients',
          name: 'Клиенты, проживавшие в один период',
        },
      ],

      weekdays: [
        { id: 1, name: 'Понедельник' },
        { id: 2, name: 'Вторник' },
        { id: 3, name: 'Среда' },
        { id: 4, name: 'Четверг' },
        { id: 5, name: 'Пятница' },
        { id: 6, name: 'Суббота' },
        { id: 7, name: 'Воскресенье' },
      ],

      form: {
        room: null,
        city: '',
        client_id: null,
        weekday: null,
        date_from: '',
        date_to: '',
      },

      result: null,
      loading: false,
      error: '',
    }
  },

  computed: {
    clientOptions() {
      return this.clients.map(client => ({
        id: client.id,
        name: [
          client.last_name,
          client.first_name,
          client.patronymic,
        ].filter(Boolean).join(' '),
      }))
    },

    needsClient() {
      return (
        this.reportType === 'cleaners' ||
        this.reportType === 'same-period-clients'
      )
    },

    needsPeriod() {
      return this.reportType !== 'clients-by-city'
    },
  },

  watch: {
    reportType() {
      this.result = null
      this.error = ''
    },

    form: {
      deep: true,
      handler() {
        this.result = null
      },
    },
  },

  mounted() {
    this.loadData()
  },

  methods: {
    async loadData() {
      try {
        const [rooms, clients] = await Promise.all([
          api.get('/api/rooms/'),
          api.get('/api/clients/'),
        ])

        this.rooms = rooms.data
        this.clients = clients.data
      } catch {
        this.error = 'Не удалось загрузить данные'
      }
    },

    async runReport() {
      this.error = ''
      this.result = null

      const params = {}

      if (this.needsPeriod) {
        if (!this.form.date_from || !this.form.date_to) {
          this.error = 'Укажите период'
          return
        }

        if (this.form.date_from > this.form.date_to) {
          this.error = 'Некорректный период'
          return
        }

        params.date_from = this.form.date_from
        params.date_to = this.form.date_to
      }

      if (this.reportType === 'room-clients') {
        if (!this.form.room) {
          this.error = 'Выберите номер'
          return
        }

        params.room = this.form.room
      }

      if (this.reportType === 'clients-by-city') {
        if (!this.form.city.trim()) {
          this.error = 'Укажите город'
          return
        }

        params.city = this.form.city.trim()
      }

      if (this.needsClient) {
        if (!this.form.client_id) {
          this.error = 'Выберите клиента'
          return
        }

        params.client_id = this.form.client_id
      }

      if (this.reportType === 'cleaners') {
        if (!this.form.weekday) {
          this.error = 'Выберите день недели'
          return
        }

        params.weekday = this.form.weekday
      }

      this.loading = true

      try {
        const response = await api.get(
          `/api/reports/${this.reportType}/`,
          { params }
        )

        this.result = response.data
      } catch (error) {
        const data = error.response?.data

        this.error = data
          ? Object.values(data).flat().join(' ')
          : 'Не удалось выполнить запрос'
      } finally {
        this.loading = false
      }
    },

    getEmployeeName(id) {
      const employee = this.result.employees.find(
        item => item.id === id
      )

      if (!employee) {
        return id
      }

      return [
        employee.last_name,
        employee.first_name,
        employee.patronymic,
      ].filter(Boolean).join(' ')
    },
  },
}
</script>