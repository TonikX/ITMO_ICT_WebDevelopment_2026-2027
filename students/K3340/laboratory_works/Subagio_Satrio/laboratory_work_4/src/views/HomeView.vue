<template>
  <div>
    <v-alert type="info" variant="tonal" class="mb-4">
      Информационная система менеджера отдела маркетинга рекламного агентства «Луч».
      Управление прайс-листом, заказчиками, исполнителями, заявками и платежами.
    </v-alert>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <v-row>
      <v-col cols="12" sm="6" md="3">
        <v-card class="pa-4">
          <div class="text-caption">Неоплаченные платёжные поручения</div>
          <div class="text-h4">{{ unpaidCount }}</div>
        </v-card>
      </v-col>
      <v-col cols="12" sm="6" md="3">
        <v-card class="pa-4">
          <div class="text-caption">Заявки за {{ periodLabel }}</div>
          <div class="text-h4">{{ periodOrders.length }}</div>
        </v-card>
      </v-col>
      <v-col cols="12" sm="6" md="3">
        <v-card class="pa-4">
          <div class="text-caption">Услуг в прайс-листе</div>
          <div class="text-h4">{{ services.length }}</div>
        </v-card>
      </v-col>
      <v-col cols="12" sm="6" md="3">
        <v-card class="pa-4">
          <div class="text-caption">Сумма заявок за {{ periodLabel }}</div>
          <div class="text-h5">{{ money(periodTotal) }} ₽</div>
        </v-card>
      </v-col>
    </v-row>

    <h2 class="text-h6 mt-6 mb-3">Разделы системы</h2>
    <v-row>
      <v-col v-for="card in cards" :key="card.to" cols="12" sm="6" md="4">
        <v-card :to="card.to" hover>
          <v-card-title class="text-subtitle-1">{{ card.title }}</v-card-title>
          <v-card-text>{{ card.text }}</v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <h2 class="text-h6 mt-6 mb-3">Последние заявки</h2>
    <v-table density="compact">
      <thead>
        <tr>
          <th>№</th>
          <th>Дата</th>
          <th>Заказчик</th>
          <th>Статус</th>
          <th class="text-right">Сумма, ₽</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="order in recentOrders" :key="order.id">
          <td>
            <router-link :to="`/orders/${order.id}`">{{ order.id }}</router-link>
          </td>
          <td>{{ order.order_date }}</td>
          <td>{{ order.client_name }}</td>
          <td>{{ statusLabel(order.status) }}</td>
          <td class="text-right">{{ money(order.total_amount) }}</td>
        </tr>
        <tr v-if="!recentOrders.length">
          <td colspan="5" class="text-center text-medium-emphasis">Заявок пока нет</td>
        </tr>
      </tbody>
    </v-table>
  </div>
</template>

<script>
import { getAll } from '@/api'
import { STATUS_LABELS, errorText, money } from '@/format'

export default {
  name: 'HomeView',
  data() {
    return { services: [], orders: [], payments: [], loading: true, error: '' }
  },
  computed: {
    unpaidCount() {
      return this.payments.filter((payment) => !payment.is_paid).length
    },
    periodKey() {
      return new Date().toISOString().slice(0, 7)
    },
    periodLabel() {
      return new Date().toLocaleDateString('ru-RU', { month: 'long', year: 'numeric' })
    },
    periodOrders() {
      return this.orders.filter((order) => order.order_date?.startsWith(this.periodKey))
    },
    periodTotal() {
      return this.periodOrders.reduce((sum, order) => sum + Number(order.total_amount || 0), 0)
    },
    recentOrders() {
      return [...this.orders]
        .sort((a, b) => (a.order_date < b.order_date ? 1 : -1))
        .slice(0, 5)
    },
    cards() {
      return [
        { to: '/services', title: 'Прайс-лист услуг', text: 'Номенклатура услуг по видам, поиск и фильтрация.' },
        { to: '/directories', title: 'Справочники', text: 'Виды услуг, единицы измерения, материалы и состав услуг.' },
        { to: '/clients', title: 'Заказчики', text: 'Данные организаций и история их заявок.' },
        { to: '/executors', title: 'Исполнители', text: 'Сотрудники, контактные данные, деактивация.' },
        { to: '/orders', title: 'Заявки', text: 'Оформление и редактирование заявок с позициями.' },
        { to: '/payments', title: 'Платёжные поручения', text: 'Выписка поручений и отметка об оплате.' },
        { to: '/completed-works', title: 'Выполненные работы', text: 'Оплаченные работы с датой оплаты.' },
        { to: '/analytics', title: 'Аналитика', text: 'Заявки заказчиков и загрузка исполнителей.' },
        { to: '/reports', title: 'Отчёты', text: 'Отчёт о стоимости работ за квартал.' },
      ]
    },
  },
  async mounted() {
    try {
      const [services, orders, payments] = await Promise.all([
        getAll('/api/services/'),
        getAll('/api/orders/'),
        getAll('/api/payment-orders/'),
      ])
      this.services = services
      this.orders = orders
      this.payments = payments
    } catch (error) {
      this.error = errorText(error)
    } finally {
      this.loading = false
    }
  },
  methods: {
    money,
    statusLabel(status) {
      return STATUS_LABELS[status] || status
    },
  },
}
</script>
