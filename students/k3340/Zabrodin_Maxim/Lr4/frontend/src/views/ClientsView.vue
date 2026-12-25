<template>
  <div>
    <h1 class="mb-4">Заказчики</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="pa-4 mb-6">
      <h2 class="mb-4">
        {{ editingId ? 'Редактирование заказчика' : 'Новый заказчик' }}
      </h2>

      <v-form @submit.prevent="saveClient">
        <v-text-field
          v-model="form.name"
          label="Название заказчика"
        />

        <v-text-field
          v-model="form.contact_person"
          label="Контактное лицо"
        />

        <v-text-field
          v-model="form.phone"
          label="Телефон"
        />

        <v-text-field
          v-model="form.email"
          label="Email"
          type="email"
        />

        <v-btn color="primary" type="submit">
          Сохранить
        </v-btn>

        <v-btn variant="text" @click="resetForm">
          Очистить
        </v-btn>
      </v-form>
    </v-card>

    <v-card>
      <v-table>
        <thead>
          <tr>
            <th>Заказчик</th>
            <th>Контактное лицо</th>
            <th>Телефон</th>
            <th>Email</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="client in clients" :key="client.id">
            <td>{{ client.name }}</td>
            <td>{{ client.contact_person }}</td>
            <td>{{ client.phone }}</td>
            <td>{{ client.email }}</td>

            <td>
              <v-btn size="small" @click="editClient(client)">
                Изменить
              </v-btn>

              <v-btn
                size="small"
                class="ml-2"
                @click="selectClient(client)"
              >
                Заявки
              </v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card v-if="selectedClient" class="mt-6 pa-4">
      <h2 class="mb-4">
        Заявки заказчика: {{ selectedClient.name }}
      </h2>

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

      <v-table class="mt-4">
        <thead>
          <tr>
            <th>Номер заявки</th>
            <th>Дата оформления</th>
            <th>Статус</th>
          </tr>
        </thead>

        <tbody>
          <tr
            v-for="application in applications"
            :key="application.id"
          >
            <td>{{ application.id }}</td>
            <td>{{ application.created_on }}</td>
            <td>{{ statusName(application.status) }}</td>
          </tr>
        </tbody>
      </v-table>

      <p v-if="!applications.length" class="mt-4">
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
      editingId: null,
      error: '',

      selectedClient: null,
      applications: [],
      dateFrom: '',
      dateTo: '',

      form: {
        name: '',
        contact_person: '',
        phone: '',
        email: ''
      }
    }
  },

  methods: {
    async loadClients() {
      try {
        const response = await api.get('clients/')
        this.clients = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить заказчиков'
      }
    },

    async saveClient() {
      this.error = ''

      try {
        if (this.editingId) {
          await api.patch(
            `clients/${this.editingId}/`,
            this.form
          )
        } else {
          await api.post('clients/', this.form)
        }

        this.resetForm()
        await this.loadClients()

      } catch (error) {
        this.error = JSON.stringify(error.response?.data)
          || 'Ошибка сохранения'
      }
    },

    editClient(client) {
      this.editingId = client.id

      this.form = {
        name: client.name,
        contact_person: client.contact_person,
        phone: client.phone,
        email: client.email
      }
    },

    resetForm() {
      this.editingId = null

      this.form = {
        name: '',
        contact_person: '',
        phone: '',
        email: ''
      }
    },

    selectClient(client) {
      this.selectedClient = client
      this.applications = []
      this.dateFrom = ''
      this.dateTo = ''

      this.loadApplications()
    },

    async loadApplications() {
      const params = {
        client: this.selectedClient.id
      }

      if (this.dateFrom) {
        params.date_from = this.dateFrom
      }

      if (this.dateTo) {
        params.date_to = this.dateTo
      }

      try {
        this.error = ''

        const response = await api.get('applications/', {
          params
        })

        this.applications = response.data

      } catch (error) {
        this.error = 'Не удалось получить заявки. Проверьте даты'
      }
    },

    statusName(status) {
      const names = {
        new: 'Новая',
        approved: 'Согласована',
        awaiting_payment: 'Ожидает оплаты',
        completed: 'Выполнена',
        cancelled: 'Отменена'
      }

      return names[status] || status
    }
  },

  mounted() {
    this.loadClients()
  }
}
</script>