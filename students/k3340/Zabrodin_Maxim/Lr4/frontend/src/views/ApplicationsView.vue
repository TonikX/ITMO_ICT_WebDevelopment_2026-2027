<template>
  <div>
    <h1 class="mb-4">Заявки</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="pa-4 mb-6">
      <h2 class="mb-4">Новая заявка</h2>

      <v-select
        v-model="newClient"
        :items="clients"
        item-title="name"
        item-value="id"
        label="Заказчик"
      />

      <v-btn
        color="primary"
        :disabled="!newClient"
        @click="createApplication"
      >
        Создать заявку
      </v-btn>
    </v-card>

    <v-card class="pa-4 mb-6">
      <h2 class="mb-4">Фильтры</h2>

      <v-row>
        <v-col>
          <v-select
            v-model="filterClient"
            :items="clients"
            item-title="name"
            item-value="id"
            label="Заказчик"
            clearable
          />
        </v-col>

        <v-col>
          <v-select
            v-model="filterStatus"
            :items="statuses"
            label="Статус"
            clearable
          />
        </v-col>
      </v-row>

      <v-row>
        <v-col>
          <v-text-field
            v-model="dateFrom"
            label="Дата с"
            type="date"
          />
        </v-col>

        <v-col>
          <v-text-field
            v-model="dateTo"
            label="Дата по"
            type="date"
          />
        </v-col>
      </v-row>

      <v-btn color="primary" @click="loadApplications">
        Найти заявки
      </v-btn>

      <v-btn variant="text" @click="resetFilters">
        Сбросить
      </v-btn>
    </v-card>

    <v-card>
      <v-table>
        <thead>
          <tr>
            <th>Номер</th>
            <th>Заказчик</th>
            <th>Дата оформления</th>
            <th>Дата согласования</th>
            <th>Статус</th>
            <th>Карточка</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="application in applications" :key="application.id">
            <td>№{{ application.id }}</td>
            <td>{{ clientName(application.client) }}</td>
            <td>{{ application.created_on }}</td>
            <td>{{ application.agreed_on || '—' }}</td>
            <td>{{ statusName(application.status) }}</td>
            <td>
              <v-btn
                size="small"
                :to="`/applications/${application.id}`"
              >
                Открыть
              </v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>

      <p v-if="!applications.length" class="pa-4">
        Заявки не найдены
      </p>
    </v-card>
  </div>
</template>

<script>
import api from '@/api'

export default {
  data() {
    return {
      clients: [],
      applications: [],
      newClient: null,
      filterClient: null,
      filterStatus: null,
      dateFrom: '',
      dateTo: '',
      error: '',

      statuses: [
        { title: 'Новая', value: 'new' },
        { title: 'Согласована', value: 'approved' },
        { title: 'Ожидает оплаты', value: 'awaiting_payment' },
        { title: 'Выполнена', value: 'completed' },
        { title: 'Отменена', value: 'cancelled' }
      ]
    }
  },

  methods: {
    async loadClients() {
      try {
        this.clients = (await api.get('clients/')).data
      } catch (error) {
        this.error = 'Не удалось загрузить заказчиков'
      }
    },

    async loadApplications() {
      const params = {}

      if (this.filterClient) params.client = this.filterClient
      if (this.filterStatus) params.status = this.filterStatus
      if (this.dateFrom) params.date_from = this.dateFrom
      if (this.dateTo) params.date_to = this.dateTo

      try {
        this.error = ''
        const response = await api.get('applications/', { params })
        this.applications = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить заявки'
      }
    },

    async createApplication() {
      try {
        this.error = ''

        const response = await api.post('applications/', {
          client: this.newClient
        })

        this.$router.push(`/applications/${response.data.id}`)

      } catch (error) {
        this.error = 'Не удалось создать заявку'
      }
    },

    resetFilters() {
      this.filterClient = null
      this.filterStatus = null
      this.dateFrom = ''
      this.dateTo = ''
      this.loadApplications()
    },

    clientName(id) {
      const client = this.clients.find(client => client.id === id)
      return client ? client.name : id
    },

    statusName(value) {
      const status = this.statuses.find(status => status.value === value)
      return status ? status.title : value
    }
  },

  mounted() {
    this.loadClients()
    this.loadApplications()
  }
}
</script>