<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Заказчики</h1>
      <v-spacer />
      <v-btn color="primary" @click="openCreate">Добавить заказчика</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-text-field
      v-model="search"
      label="Поиск по организации, контактному лицу, e-mail"
      clearable
      density="compact"
      class="mb-3"
    />

    <v-table>
      <thead>
        <tr>
          <th>Организация</th>
          <th>Контактное лицо</th>
          <th>Телефон</th>
          <th>E-mail</th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr v-for="client in filtered" :key="client.id">
          <td>{{ client.company_name }}</td>
          <td>{{ client.contact_person }}</td>
          <td>{{ client.phone }}</td>
          <td>{{ client.email }}</td>
          <td class="text-right">
            <v-btn size="small" variant="text" @click="openHistory(client)">История</v-btn>
            <v-btn size="small" variant="text" @click="openEdit(client)">Изменить</v-btn>
          </td>
        </tr>
        <tr v-if="!filtered.length">
          <td colspan="5" class="text-center text-medium-emphasis py-4">Заказчиков нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="520">
      <v-card>
        <v-card-title>{{ editing ? 'Изменение заказчика' : 'Новый заказчик' }}</v-card-title>
        <v-card-text>
          <v-text-field v-model="form.company_name" label="Организация" />
          <v-text-field v-model="form.contact_person" label="Контактное лицо" />
          <v-text-field v-model="form.phone" label="Телефон" />
          <v-text-field v-model="form.email" label="E-mail" type="email" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="historyDialog" max-width="760">
      <v-card v-if="historyClient">
        <v-card-title>История заявок — {{ historyClient.company_name }}</v-card-title>
        <v-card-text>
          <v-alert v-if="historyError" type="error" variant="tonal" class="mb-2">
            {{ historyError }}
          </v-alert>
          <v-table density="compact">
            <thead>
              <tr>
                <th>№</th>
                <th>Дата</th>
                <th>Статус</th>
                <th class="text-right">Сумма, ₽</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in historyOrders" :key="order.id">
                <td>
                  <router-link :to="`/orders/${order.id}`" @click="historyDialog = false">
                    {{ order.id }}
                  </router-link>
                </td>
                <td>{{ order.order_date }}</td>
                <td>{{ statusLabel(order.status) }}</td>
                <td class="text-right">{{ money(order.total_amount) }}</td>
              </tr>
              <tr v-if="!historyOrders.length">
                <td colspan="4" class="text-center text-medium-emphasis py-3">Заявок нет</td>
              </tr>
            </tbody>
          </v-table>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="historyDialog = false">Закрыть</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api, { getAll } from '@/api'
import { STATUS_LABELS, errorText, money } from '@/format'

export default {
  name: 'ClientListView',
  data() {
    return {
      clients: [],
      search: '',
      error: '',
      dialog: false,
      editing: null,
      form: {},
      saving: false,
      historyDialog: false,
      historyClient: null,
      historyOrders: [],
      historyError: '',
    }
  },
  computed: {
    filtered() {
      const term = this.search.trim().toLowerCase()
      if (!term) return this.clients
      return this.clients.filter((client) =>
        [client.company_name, client.contact_person, client.email]
          .join(' ')
          .toLowerCase()
          .includes(term),
      )
    },
  },
  async mounted() {
    await this.load()
  },
  methods: {
    money,
    statusLabel(status) {
      return STATUS_LABELS[status] || status
    },
    async load() {
      try {
        this.clients = await getAll('/api/clients/')
      } catch (error) {
        this.error = errorText(error)
      }
    },
    openCreate() {
      this.editing = null
      this.form = { company_name: '', contact_person: '', phone: '', email: '' }
      this.dialog = true
    },
    openEdit(client) {
      this.editing = client
      this.form = {
        company_name: client.company_name,
        contact_person: client.contact_person,
        phone: client.phone,
        email: client.email,
      }
      this.dialog = true
    },
    async save() {
      this.saving = true
      this.error = ''
      try {
        if (this.editing) {
          await api.patch(`/api/clients/${this.editing.id}/`, this.form)
        } else {
          await api.post('/api/clients/', this.form)
        }
        this.dialog = false
        await this.load()
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.saving = false
      }
    },
    async openHistory(client) {
      this.historyClient = client
      this.historyOrders = []
      this.historyError = ''
      this.historyDialog = true
      try {
        this.historyOrders = await getAll('/api/orders/', { client: client.id })
      } catch (error) {
        this.historyError = errorText(error)
      }
    },
  },
}
</script>
