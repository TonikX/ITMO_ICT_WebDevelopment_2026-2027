<template>
  <v-container>
    <h1 class="mb-5">Клиенты</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="message" type="success" class="mb-4">
      {{ message }}
    </v-alert>

    <v-btn color="primary" class="mb-4" @click="addClient">
      Добавить клиента
    </v-btn>

    <v-progress-linear v-if="loading" indeterminate />

    <!-- Список клиентов -->
    <v-card class="mb-5">
      <v-table>
        <thead>
          <tr>
            <th>Фамилия</th>
            <th>Имя</th>
            <th>Отчество</th>
            <th>Паспорт</th>
            <th>Город</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="client in clients" :key="client.id">
            <td>{{ client.last_name }}</td>
            <td>{{ client.first_name }}</td>
            <td>{{ client.patronymic }}</td>
            <td>{{ client.passport_number }}</td>
            <td>{{ client.city }}</td>

            <td>
              <v-btn
                color="primary"
                variant="text"
                @click="editClient(client)"
              >
                Редактировать
              </v-btn>

              <v-btn
                variant="text"
                @click="selectedClient = client"
              >
                История
              </v-btn>
            </td>
          </tr>

          <tr v-if="!loading && clients.length === 0">
            <td colspan="6">Клиенты отсутствуют</td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <!-- Добавление и редактирование -->
    <v-card v-if="showForm" class="pa-6 mb-5" max-width="650">
      <h2 class="mb-4">
        {{ editingId ? 'Редактирование клиента' : 'Добавление клиента' }}
      </h2>

      <v-form @submit.prevent="saveClient">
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
          v-model="form.passport_number"
          label="Номер паспорта"
          variant="outlined"
        />

        <v-text-field
          v-model="form.city"
          label="Город"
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

    <!-- История проживания -->
    <v-card v-if="selectedClient" class="pa-5">
      <h2 class="mb-4">
        История проживания:
        {{ selectedClient.last_name }}
        {{ selectedClient.first_name }}
      </h2>

      <v-table>
        <thead>
          <tr>
            <th>Номер</th>
            <th>Дата заселения</th>
            <th>Дата выселения</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="stay in clientHistory" :key="stay.id">
            <td>{{ getRoomNumber(stay.room) }}</td>
            <td>{{ stay.check_in }}</td>
            <td>{{ stay.check_out || 'Не выселен' }}</td>
          </tr>

          <tr v-if="clientHistory.length === 0">
            <td colspan="3">История проживания отсутствует</td>
          </tr>
        </tbody>
      </v-table>

      <v-btn class="mt-4" variant="text" @click="selectedClient = null">
        Закрыть
      </v-btn>
    </v-card>
  </v-container>
</template>

<script>
import api from '../services/api'

function emptyForm() {
  return {
    last_name: '',
    first_name: '',
    patronymic: '',
    passport_number: '',
    city: '',
  }
}

export default {
  data() {
    return {
      clients: [],
      rooms: [],
      stays: [],
      form: emptyForm(),
      editingId: null,
      selectedClient: null,
      showForm: false,
      loading: false,
      saving: false,
      error: '',
      message: '',
    }
  },

  computed: {
    clientHistory() {
      if (!this.selectedClient) {
        return []
      }

      return this.stays.filter(
        stay => stay.client === this.selectedClient.id
      )
    },
  },

  mounted() {
    this.loadData()
  },

  methods: {
    async loadData() {
      this.loading = true

      try {
        const [clients, rooms, stays] = await Promise.all([
          api.get('/api/clients/'),
          api.get('/api/rooms/'),
          api.get('/api/stays/'),
        ])

        this.clients = clients.data
        this.rooms = rooms.data
        this.stays = stays.data

        if (this.selectedClient) {
          this.selectedClient = this.clients.find(
            client => client.id === this.selectedClient.id
          ) || null
        }
      } catch {
        this.error = 'Не удалось загрузить данные'
      } finally {
        this.loading = false
      }
    },

    addClient() {
      this.editingId = null
      this.form = emptyForm()
      this.showForm = true
      this.error = ''
      this.message = ''
    },

    editClient(client) {
      this.editingId = client.id

      this.form = {
        last_name: client.last_name,
        first_name: client.first_name,
        patronymic: client.patronymic,
        passport_number: client.passport_number,
        city: client.city,
      }

      this.showForm = true
      this.error = ''
      this.message = ''
    },

    async saveClient() {
      this.error = ''
      this.message = ''

      if (
        !this.form.last_name.trim() ||
        !this.form.first_name.trim() ||
        !this.form.passport_number.trim() ||
        !this.form.city.trim()
      ) {
        this.error = 'Заполните обязательные поля'
        return
      }

      this.saving = true

      try {
        if (this.editingId) {
          await api.patch(
            `/api/clients/${this.editingId}/`,
            this.form
          )

          this.message = 'Данные клиента обновлены'
        } else {
          await api.post('/api/clients/', this.form)

          this.message = 'Клиент успешно добавлен'
        }

        this.showForm = false

        await this.loadData()
      } catch (error) {
        const data = error.response?.data

        this.error = data
          ? Object.values(data).flat().join(' ')
          : 'Не удалось сохранить данные'
      } finally {
        this.saving = false
      }
    },

    getRoomNumber(id) {
      const room = this.rooms.find(room => room.id === id)
      return room ? room.number : id
    },
  },
}
</script>