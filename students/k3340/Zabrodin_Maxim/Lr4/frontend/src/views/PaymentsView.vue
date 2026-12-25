<template>
  <div>
    <h1 class="mb-4">Платёжные поручения</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="pa-4 mb-6">
      <v-row>
        <v-col>
          <v-text-field
            v-model="dateFrom"
            label="Дата выставления с"
            type="date"
          />
        </v-col>

        <v-col>
          <v-text-field
            v-model="dateTo"
            label="Дата выставления по"
            type="date"
          />
        </v-col>

        <v-col>
          <v-select
            v-model="status"
            :items="statuses"
            label="Статус"
            clearable
          />
        </v-col>
      </v-row>

      <v-btn color="primary" @click="loadPayments">
        Найти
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
            <th>Услуги</th>
            <th>Сумма, руб.</th>
            <th>Дата выставления</th>
            <th>Дата оплаты</th>
            <th>Статус</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="payment in payments" :key="payment.id">
            <td>{{ payment.number }}</td>
            <td>{{ payment.client_name }}</td>
            <td>{{ serviceNames(payment.items) }}</td>
            <td>{{ payment.amount }}</td>
            <td>{{ payment.issued_on }}</td>
            <td>{{ payment.paid_on || '—' }}</td>
            <td>{{ statusName(payment.status) }}</td>

            <td>
              <v-btn
                size="small"
                variant="text"
                :to="`/applications/${payment.application}`"
              >
                Заявка
              </v-btn>

              <template v-if="payment.status === 'issued'">
                <v-btn
                  size="small"
                  color="success"
                  :disabled="busy"
                  @click="changePayment(payment, 'confirm-payment')"
                >
                  Подтвердить оплату
                </v-btn>

                <v-btn
                  size="small"
                  color="error"
                  variant="text"
                  :disabled="busy"
                  @click="changePayment(payment, 'cancel')"
                >
                  Отменить
                </v-btn>
              </template>
            </td>
          </tr>
        </tbody>
      </v-table>

      <p v-if="!payments.length" class="pa-4">
        Платёжные поручения не найдены
      </p>
    </v-card>
  </div>
</template>

<script>
import api from '@/api'

export default {
  data() {
    return {
      payments: [],
      dateFrom: '',
      dateTo: '',
      status: null,
      busy: false,
      error: '',

      statuses: [
        { title: 'Выставлено', value: 'issued' },
        { title: 'Оплачено', value: 'paid' },
        { title: 'Отменено', value: 'cancelled' }
      ]
    }
  },

  methods: {
    async loadPayments() {
      const params = {}

      if (this.dateFrom) params.date_from = this.dateFrom
      if (this.dateTo) params.date_to = this.dateTo
      if (this.status) params.status = this.status

      try {
        this.error = ''

        const response = await api.get('payment-orders/', {
          params
        })

        this.payments = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить платёжные поручения'
      }
    },

    async changePayment(payment, action) {
      const question = action === 'cancel'
        ? 'Отменить поручение и заявку?'
        : 'Подтвердить оплату?'

      if (!confirm(question)) {
        return
      }

      this.busy = true
      this.error = ''

      try {
        await api.post(
          `applications/${payment.application}/${action}/`
        )

        await this.loadPayments()

      } catch (error) {
        this.error = JSON.stringify(error.response?.data)
          || 'Не удалось изменить статус'
      } finally {
        this.busy = false
      }
    },

    resetFilters() {
      this.dateFrom = ''
      this.dateTo = ''
      this.status = null
      this.loadPayments()
    },

    serviceNames(items) {
      return items.map(item => item.service_details.name).join(', ')
    },

    statusName(value) {
      const status = this.statuses.find(status => status.value === value)
      return status ? status.title : value
    }
  },

  mounted() {
    this.loadPayments()
  }
}
</script>