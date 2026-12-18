<template>
  <div>
    <h1 class="text-h5 mb-4">Аналитика</h1>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-row dense class="mb-3">
      <v-col cols="12" md="2">
        <v-text-field v-model="dateFrom" label="С даты" type="date" density="compact" />
      </v-col>
      <v-col cols="12" md="2">
        <v-text-field v-model="dateTo" label="По дату" type="date" density="compact" />
      </v-col>
      <v-col cols="12" md="3">
        <v-select
          v-model="client"
          :items="clients"
          item-title="company_name"
          item-value="id"
          label="Заказчик (для заявок)"
          clearable
          density="compact"
        />
      </v-col>
      <v-col cols="12" md="2" class="d-flex align-center">
        <v-btn color="primary" :loading="loading" @click="load">Показать</v-btn>
      </v-col>
    </v-row>

    <h2 class="text-h6 mb-2">Заявки заказчиков за период</h2>
    <v-expansion-panels v-if="clientOrders.length" class="mb-6">
      <v-expansion-panel
        v-for="group in clientOrders"
        :key="group.client"
        :title="group.client"
        :text="`Заявок: ${group.orders.length}`"
      >
        <v-expansion-panel-text>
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
              <tr v-for="order in group.orders" :key="order.id">
                <td>{{ order.id }}</td>
                <td>{{ order.order_date }}</td>
                <td>{{ statusLabel(order.status) }}</td>
                <td class="text-right">{{ money(order.total_amount) }}</td>
              </tr>
            </tbody>
          </v-table>
        </v-expansion-panel-text>
      </v-expansion-panel>
    </v-expansion-panels>
    <div v-else class="text-medium-emphasis mb-6">Заявок за период нет</div>

    <h2 class="text-h6 mb-2">Исполнители и количество выполненных заявок</h2>
    <v-table>
      <thead>
        <tr>
          <th>Исполнитель</th>
          <th class="text-right">Заявок</th>
          <th class="text-right">Позиций</th>
          <th class="text-right">Сумма, ₽</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="row in workload" :key="row.executor_pk">
          <td>{{ row.executor_last_name }} {{ row.executor_first_name }}</td>
          <td class="text-right">{{ row.orders_count }}</td>
          <td class="text-right">{{ row.items_count }}</td>
          <td class="text-right">{{ money(row.total_amount) }}</td>
        </tr>
        <tr v-if="!workload.length">
          <td colspan="4" class="text-center text-medium-emphasis py-4">Данных нет</td>
        </tr>
      </tbody>
    </v-table>
  </div>
</template>

<script>
import api, { getAll } from '@/api'
import { STATUS_LABELS, errorText, money } from '@/format'

export default {
  name: 'AnalyticsView',
  data() {
    return {
      clientOrders: [],
      workload: [],
      clients: [],
      dateFrom: '',
      dateTo: '',
      client: null,
      loading: false,
      error: '',
    }
  },
  async mounted() {
    try {
      this.clients = await getAll('/api/clients/')
    } catch (error) {
      this.error = errorText(error)
    }
    await this.load()
  },
  methods: {
    money,
    statusLabel(status) {
      return STATUS_LABELS[status] || status
    },
    async load() {
      this.loading = true
      this.error = ''
      const params = {}
      if (this.dateFrom) params.date_from = this.dateFrom
      if (this.dateTo) params.date_to = this.dateTo
      const orderParams = { ...params }
      if (this.client) orderParams.client = this.client
      try {
        const [clientOrders, workload] = await Promise.all([
          api.get('/api/analytics/client-orders/', { params: orderParams }),
          api.get('/api/analytics/executor-workload/', { params }),
        ])
        this.clientOrders = clientOrders.data.results
        this.workload = workload.data.results
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.loading = false
      }
    },
  },
}
</script>
