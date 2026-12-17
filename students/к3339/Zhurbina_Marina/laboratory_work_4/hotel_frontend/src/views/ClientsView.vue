<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Клиенты</h1>
      <v-spacer />
      <v-btn color="primary" @click="openCreate">Добавить клиента</v-btn>
    </div>

    <div class="d-flex mb-4">
      <v-text-field
        v-model="searchLastName"
        label="Поиск по фамилии"
        density="compact"
        hide-details
        max-width="220px"
        class="mr-4"
      />
      <v-text-field
        v-model="searchCity"
        label="Поиск по городу"
        density="compact"
        hide-details
        max-width="220px"
      />
    </div>

    <v-alert v-if="error" type="error" :text="error" class="mb-4" />

    <v-table>
      <thead>
        <tr>
          <th>Паспорт</th>
          <th>ФИО</th>
          <th>Город</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="client in filteredClients" :key="client.id">
          <td>{{ client.passport_number }}</td>
          <td>{{ fullName(client) }}</td>
          <td>{{ client.city }}</td>
          <td>
            <v-btn icon="mdi-card-account-details" variant="text" size="small" @click="openCard(client)" />
            <v-btn icon="mdi-pencil" variant="text" size="small" @click="openEdit(client)" />
          </td>
        </tr>
        <tr v-if="!filteredClients.length">
          <td colspan="4">Клиентов нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="cardDialog" max-width="640">
      <v-card :title="selectedClient ? fullName(selectedClient) : ''">
        <v-card-text v-if="selectedClient">
          <div>Паспорт: {{ selectedClient.passport_number }}</div>
          <div>Город: {{ selectedClient.city }}</div>

          <v-btn
            color="primary"
            variant="tonal"
            class="my-4"
            :disabled="cityLoading"
            @click="querySameCity"
          >
            Сколько клиентов из города «{{ selectedClient.city }}»?
          </v-btn>
          <v-alert
            v-if="cityResult !== null"
            type="info"
            :text="`Клиентов из города «${selectedClient.city}»: ${cityResult}`"
            class="mb-4"
          />

          <h3 class="text-h6">История проживаний</h3>
          <v-table>
            <thead>
              <tr>
                <th>Номер</th>
                <th>Заезд</th>
                <th>Выезд</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="stay in selectedClient.stays" :key="stay.id">
                <td>{{ stay.room.room_number }}</td>
                <td>{{ formatDate(stay.settlement_date) }}</td>
                <td>{{ formatDate(stay.departure_date) }}</td>
              </tr>
              <tr v-if="!selectedClient.stays.length">
                <td colspan="3">Проживаний нет</td>
              </tr>
            </tbody>
          </v-table>
          <v-alert v-if="cardError" type="error" :text="cardError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="cardDialog = false">Закрыть</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="dialog" max-width="480">
      <v-card :title="editingId ? 'Редактирование клиента' : 'Новый клиент'">
        <v-card-text>
          <v-text-field v-model="form.passport_number" label="Номер паспорта" />
          <v-text-field v-model="form.last_name" label="Фамилия" />
          <v-text-field v-model="form.first_name" label="Имя" />
          <v-text-field v-model="form.middle_name" label="Отчество" />
          <v-text-field v-model="form.city" label="Город прибытия" />
          <v-alert v-if="formError" type="error" :text="formError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :disabled="saving" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { errorText } from '@/api/errors'

export default {
  name: 'ClientsView',
  data() {
    return {
      clients: [],
      searchLastName: '',
      searchCity: '',
      cardDialog: false,
      selectedClient: null,
      cityResult: null,
      cityLoading: false,
      cardError: '',
      dialog: false,
      editingId: null,
      form: {},
      error: '',
      formError: '',
      saving: false
    }
  },
  computed: {
    filteredClients() {
      const last = this.searchLastName.trim().toLowerCase()
      const city = this.searchCity.trim().toLowerCase()
      return this.clients.filter(
        (c) =>
          (!last || c.last_name.toLowerCase().includes(last)) &&
          (!city || (c.city || '').toLowerCase().includes(city))
      )
    }
  },
  methods: {
    fullName(client) {
      return [client.last_name, client.first_name, client.middle_name]
        .filter(Boolean)
        .join(' ')
    },
    formatDate(value) {
      return value ? value.split('-').reverse().join('.') : '—'
    },
    async fetchClients() {
      try {
        const response = await http.get('/api/clients/')
        this.clients = response.data
      } catch (e) {
        this.error = errorText(e)
      }
    },
    async openCard(client) {
      this.selectedClient = null
      this.cityResult = null
      this.cardError = ''
      this.cardDialog = true
      try {
        const response = await http.get(`/api/clients/${client.id}/`)
        this.selectedClient = response.data
      } catch (e) {
        this.cardError = errorText(e)
      }
    },
    async querySameCity() {
      if (this.cityLoading || !this.selectedClient) return
      this.cityLoading = true
      this.cityResult = null
      try {
        const response = await http.get('/api/queries/city-clients/', {
          params: { city: this.selectedClient.city }
        })
        this.cityResult = response.data.clients_count
      } catch (e) {
        this.cardError = errorText(e)
      } finally {
        this.cityLoading = false
      }
    },
    openCreate() {
      this.editingId = null
      this.form = {
        passport_number: '',
        last_name: '',
        first_name: '',
        middle_name: '',
        city: ''
      }
      this.formError = ''
      this.dialog = true
    },
    openEdit(client) {
      this.editingId = client.id
      this.form = { ...client }
      this.formError = ''
      this.dialog = true
    },
    async save() {
      if (this.saving) return
      this.saving = true
      this.formError = ''
      const payload = {
        passport_number: this.form.passport_number,
        last_name: this.form.last_name,
        first_name: this.form.first_name,
        middle_name: this.form.middle_name,
        city: this.form.city
      }
      try {
        if (this.editingId) {
          await http.patch(`/api/clients/${this.editingId}/`, payload)
        } else {
          await http.post('/api/clients/', payload)
        }
        this.dialog = false
        await this.fetchClients()
      } catch (e) {
        this.formError = errorText(e)
      } finally {
        this.saving = false
      }
    }
  },
  mounted() {
    this.fetchClients()
  }
}
</script>
