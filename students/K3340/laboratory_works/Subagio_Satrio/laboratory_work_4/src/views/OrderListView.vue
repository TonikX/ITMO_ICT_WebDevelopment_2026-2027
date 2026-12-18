<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Заявки</h1>
      <v-spacer />
      <v-btn color="primary" @click="openCreate">Оформить заявку</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-row dense class="mb-3">
      <v-col cols="12" md="3">
        <v-select
          v-model="filters.client"
          :items="clients"
          item-title="company_name"
          item-value="id"
          label="Заказчик"
          clearable
          density="compact"
        />
      </v-col>
      <v-col cols="12" md="3">
        <v-select
          v-model="filters.status"
          :items="statusOptions"
          item-title="title"
          item-value="value"
          label="Статус"
          clearable
          density="compact"
        />
      </v-col>
      <v-col cols="12" md="3">
        <v-text-field
          v-model="filters.dateFrom"
          label="С даты"
          type="date"
          density="compact"
        />
      </v-col>
      <v-col cols="12" md="3">
        <v-text-field v-model="filters.dateTo" label="По дату" type="date" density="compact" />
      </v-col>
    </v-row>

    <v-table>
      <thead>
        <tr>
          <th>№</th>
          <th>Дата</th>
          <th>Заказчик</th>
          <th>Статус</th>
          <th>Позиции</th>
          <th class="text-right">Сумма, ₽</th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr v-for="order in filtered" :key="order.id">
          <td>{{ order.id }}</td>
          <td>{{ order.order_date }}</td>
          <td>{{ order.client_name }}</td>
          <td>{{ statusLabel(order.status) }}</td>
          <td>{{ order.items?.length || 0 }}</td>
          <td class="text-right">{{ money(order.total_amount) }}</td>
          <td class="text-right">
            <v-btn size="small" variant="text" :to="`/orders/${order.id}`">Открыть</v-btn>
          </td>
        </tr>
        <tr v-if="!filtered.length">
          <td colspan="7" class="text-center text-medium-emphasis py-4">Заявок нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="560">
      <v-card>
        <v-card-title>Новая заявка</v-card-title>
        <v-card-text>
          <v-select
            v-model="form.client"
            :items="clients"
            item-title="company_name"
            item-value="id"
            label="Заказчик"
          />
          <v-text-field v-model="form.order_date" label="Дата заявки" type="date" />
          <v-text-field v-model="form.contract_date" label="Дата договора" type="date" />
          <v-select
            v-model="form.status"
            :items="statusOptions"
            item-title="title"
            item-value="value"
            label="Статус"
          />
          <v-textarea v-model="form.note" label="Примечание" rows="2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Создать</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api, { getAll } from '@/api'
import {
  STATUS_LABELS,
  STATUS_OPTIONS,
  errorText,
  money,
  today,
} from '@/format'

export default {
  name: 'OrderListView',
  data() {
    return {
      orders: [],
      clients: [],
      filters: { client: null, status: null, dateFrom: '', dateTo: '' },
      statusOptions: STATUS_OPTIONS,
      dialog: false,
      form: {},
      saving: false,
      error: '',
    }
  },
  computed: {
    filtered() {
      return this.orders.filter((order) => {
        if (this.filters.client && order.client !== this.filters.client) return false
        if (this.filters.status && order.status !== this.filters.status) return false
        if (this.filters.dateFrom && order.order_date < this.filters.dateFrom) return false
        if (this.filters.dateTo && order.order_date > this.filters.dateTo) return false
        return true
      })
    },
  },
  async mounted() {
    try {
      const [orders, clients] = await Promise.all([
        getAll('/api/orders/'),
        getAll('/api/clients/'),
      ])
      this.orders = orders
      this.clients = clients
    } catch (error) {
      this.error = errorText(error)
    }
  },
  methods: {
    money,
    statusLabel(status) {
      return STATUS_LABELS[status] || status
    },
    openCreate() {
      this.form = {
        client: null,
        order_date: today(),
        contract_date: '',
        status: 'new',
        note: '',
      }
      this.dialog = true
    },
    async save() {
      this.saving = true
      this.error = ''
      const payload = { ...this.form }
      if (!payload.contract_date) delete payload.contract_date
      try {
        const { data } = await api.post('/api/orders/', payload)
        this.dialog = false
        this.$router.push(`/orders/${data.id}`)
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
