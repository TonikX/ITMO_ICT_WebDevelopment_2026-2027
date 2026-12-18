<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Платёжные поручения</h1>
      <v-spacer />
      <v-btn color="primary" @click="openCreate">Выписать поручение</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-row dense class="mb-3">
      <v-col cols="12" md="2">
        <v-text-field v-model="filters.dateFrom" label="С даты" type="date" density="compact" />
      </v-col>
      <v-col cols="12" md="2">
        <v-text-field v-model="filters.dateTo" label="По дату" type="date" density="compact" />
      </v-col>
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
      <v-col cols="12" md="2">
        <v-select
          v-model="filters.paid"
          :items="paidOptions"
          item-title="title"
          item-value="value"
          label="Состояние"
          density="compact"
        />
      </v-col>
    </v-row>

    <v-table>
      <thead>
        <tr>
          <th>Номер</th>
          <th>Дата</th>
          <th>Заказчик</th>
          <th>Услуги</th>
          <th class="text-right">Сумма, ₽</th>
          <th>Состояние</th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr v-for="payment in filtered" :key="payment.id">
          <td>{{ payment.number }}</td>
          <td>{{ payment.issued_date }}</td>
          <td>{{ orderOf(payment)?.client_name || '—' }}</td>
          <td>{{ serviceNames(payment) }}</td>
          <td class="text-right">{{ money(payment.amount) }}</td>
          <td>
            <v-chip :color="payment.is_paid ? 'success' : 'warning'" size="small">
              {{ payment.is_paid ? `Оплачено ${payment.paid_date}` : 'Не оплачено' }}
            </v-chip>
          </td>
          <td class="text-right">
            <v-btn
              v-if="!payment.is_paid"
              size="small"
              variant="text"
              color="success"
              @click="markPaid(payment)"
            >
              Отметить оплату
            </v-btn>
            <v-btn size="small" variant="text" :to="`/orders/${payment.order}`">Заявка</v-btn>
          </td>
        </tr>
        <tr v-if="!filtered.length">
          <td colspan="7" class="text-center text-medium-emphasis py-4">Поручений нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="560">
      <v-card>
        <v-card-title>Новое платёжное поручение</v-card-title>
        <v-card-text>
          <v-select
            v-model="form.order"
            :items="availableOrders"
            :item-title="orderOptionTitle"
            item-value="id"
            label="Заявка"
            @update:model-value="onOrderChange"
          />
          <v-text-field v-model="form.number" label="Номер поручения" />
          <v-text-field v-model="form.issued_date" label="Дата выставления" type="date" />
          <v-text-field v-model="form.amount" label="Сумма" type="number" step="0.01" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Выписать</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api, { getAll } from '@/api'
import { errorText, money, today } from '@/format'

export default {
  name: 'PaymentListView',
  data() {
    return {
      payments: [],
      orders: [],
      clients: [],
      filters: { dateFrom: '', dateTo: '', client: null, paid: '' },
      paidOptions: [
        { value: '', title: 'Все' },
        { value: 'true', title: 'Оплачено' },
        { value: 'false', title: 'Не оплачено' },
      ],
      dialog: false,
      form: {},
      saving: false,
      error: '',
    }
  },
  computed: {
    orderMap() {
      return Object.fromEntries(this.orders.map((order) => [order.id, order]))
    },
    paidOrderIds() {
      return new Set(this.payments.map((payment) => payment.order))
    },
    availableOrders() {
      return this.orders.filter((order) => !this.paidOrderIds.has(order.id))
    },
    filtered() {
      return this.payments.filter((payment) => {
        if (this.filters.dateFrom && payment.issued_date < this.filters.dateFrom) return false
        if (this.filters.dateTo && payment.issued_date > this.filters.dateTo) return false
        if (this.filters.paid && String(payment.is_paid) !== this.filters.paid) return false
        if (this.filters.client) {
          const order = this.orderOf(payment)
          if (!order || order.client !== this.filters.client) return false
        }
        return true
      })
    },
  },
  async mounted() {
    await this.load()
  },
  methods: {
    money,
    async load() {
      try {
        const [payments, orders, clients] = await Promise.all([
          getAll('/api/payment-orders/'),
          getAll('/api/orders/'),
          getAll('/api/clients/'),
        ])
        this.payments = payments
        this.orders = orders
        this.clients = clients
      } catch (error) {
        this.error = errorText(error)
      }
    },
    orderOf(payment) {
      return this.orderMap[payment.order]
    },
    serviceNames(payment) {
      const order = this.orderOf(payment)
      if (!order?.items?.length) return '—'
      return order.items.map((item) => item.service_name).join(', ')
    },
    orderOptionTitle(order) {
      return `№${order.id} — ${order.client_name} (${money(order.total_amount)} ₽)`
    },
    openCreate() {
      this.form = {
        order: null,
        number: '',
        issued_date: today(),
        amount: 0,
      }
      this.dialog = true
    },
    onOrderChange(orderId) {
      const order = this.orderMap[orderId]
      if (order) this.form.amount = Number(order.total_amount)
    },
    async save() {
      this.saving = true
      this.error = ''
      try {
        await api.post('/api/payment-orders/', this.form)
        this.dialog = false
        await this.load()
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.saving = false
      }
    },
    async markPaid(payment) {
      this.error = ''
      try {
        await api.patch(`/api/payment-orders/${payment.id}/`, { paid_date: today() })
        await this.load()
      } catch (error) {
        this.error = errorText(error)
      }
    },
  },
}
</script>
