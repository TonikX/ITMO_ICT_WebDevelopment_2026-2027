<template>
  <div>
    <v-btn variant="text" to="/orders" class="mb-2">← К заявкам</v-btn>
    <v-alert v-if="error" type="error" variant="tonal" class="mb-4">{{ error }}</v-alert>

    <template v-if="order">
      <v-card class="pa-4 mb-4">
        <div class="d-flex align-center">
          <v-card-title>Заявка №{{ order.id }}</v-card-title>
          <v-spacer />
          <v-chip>{{ statusLabel(order.status) }}</v-chip>
        </div>
        <v-card-text>
          <v-row>
            <v-col cols="12" md="4">
              <v-select
                v-model="form.client"
                :items="clients"
                item-title="company_name"
                item-value="id"
                label="Заказчик"
              />
            </v-col>
            <v-col cols="12" md="2">
              <v-text-field v-model="form.order_date" label="Дата заявки" type="date" />
            </v-col>
            <v-col cols="12" md="2">
              <v-text-field v-model="form.contract_date" label="Дата договора" type="date" />
            </v-col>
            <v-col cols="12" md="2">
              <v-select
                v-model="form.status"
                :items="statusOptions"
                item-title="title"
                item-value="value"
                label="Статус"
              />
            </v-col>
          </v-row>
          <v-textarea v-model="form.note" label="Примечание" rows="2" />
          <v-btn color="primary" :loading="saving" @click="saveOrder">Сохранить заявку</v-btn>
        </v-card-text>
      </v-card>

      <div class="d-flex align-center mb-2">
        <h2 class="text-h6">Позиции заявки</h2>
        <v-spacer />
        <v-btn color="primary" size="small" @click="openItemCreate">Добавить позицию</v-btn>
      </div>
      <v-alert v-if="itemError" type="error" variant="tonal" class="mb-2">{{ itemError }}</v-alert>

      <v-table>
        <thead>
          <tr>
            <th>Услуга</th>
            <th>Исполнитель</th>
            <th class="text-right">Объём</th>
            <th class="text-right">Цена за ед., ₽</th>
            <th class="text-right">Стоимость, ₽</th>
            <th />
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in order.items" :key="item.id">
            <td>{{ item.service_name }}</td>
            <td>{{ item.executor_name }}</td>
            <td class="text-right">{{ item.quantity }}</td>
            <td class="text-right">{{ money(item.unit_price) }}</td>
            <td class="text-right">{{ money(item.subtotal) }}</td>
            <td class="text-right">
              <v-btn size="small" variant="text" @click="openItemEdit(item)">Изменить</v-btn>
              <v-btn size="small" variant="text" color="error" @click="removeItem(item)">
                Удалить
              </v-btn>
            </td>
          </tr>
          <tr v-if="!order.items?.length">
            <td colspan="6" class="text-center text-medium-emphasis py-3">Позиций нет</td>
          </tr>
        </tbody>
        <tfoot>
          <tr>
            <td colspan="4" class="text-right font-weight-bold">Итого:</td>
            <td class="text-right font-weight-bold">{{ money(order.total_amount) }}</td>
            <td />
          </tr>
        </tfoot>
      </v-table>

      <div class="mt-4">
        <v-btn variant="tonal" :to="`/payments`">Перейти к платёжным поручениям</v-btn>
      </div>
    </template>

    <v-dialog v-model="itemDialog" max-width="560">
      <v-card>
        <v-card-title>{{ editingItem ? 'Изменение позиции' : 'Новая позиция' }}</v-card-title>
        <v-card-text>
          <v-select
            v-model="itemForm.service"
            :items="services"
            item-title="name"
            item-value="id"
            label="Услуга"
            @update:model-value="onServiceChange"
          />
          <v-select
            v-model="itemForm.executor"
            :items="executors"
            item-title="full_name"
            item-value="id"
            label="Исполнитель"
          />
          <v-text-field v-model="itemForm.quantity" label="Объём работ" type="number" step="0.01" />
          <v-text-field
            v-model="itemForm.unit_price"
            label="Цена за единицу"
            type="number"
            step="0.01"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="itemDialog = false">Отмена</v-btn>
          <v-btn color="primary" :loading="savingItem" @click="saveItem">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api, { getAll } from '@/api'
import { STATUS_LABELS, STATUS_OPTIONS, errorText, money } from '@/format'

export default {
  name: 'OrderDetailView',
  data() {
    return {
      order: null,
      clients: [],
      services: [],
      executors: [],
      form: {},
      saving: false,
      error: '',
      itemDialog: false,
      editingItem: null,
      itemForm: {},
      savingItem: false,
      itemError: '',
      statusOptions: STATUS_OPTIONS,
    }
  },
  async mounted() {
    try {
      const [order, clients, services, executors] = await Promise.all([
        api.get(`/api/orders/${this.$route.params.id}/`).then((response) => response.data),
        getAll('/api/clients/'),
        getAll('/api/services/'),
        getAll('/api/executors/'),
      ])
      this.order = order
      this.clients = clients
      this.services = services
      this.executors = executors
      this.resetForm()
    } catch (error) {
      this.error = errorText(error)
    }
  },
  methods: {
    money,
    statusLabel(status) {
      return STATUS_LABELS[status] || status
    },
    resetForm() {
      this.form = {
        client: this.order.client,
        order_date: this.order.order_date,
        contract_date: this.order.contract_date || '',
        status: this.order.status,
        note: this.order.note || '',
      }
    },
    async reloadOrder() {
      const { data } = await api.get(`/api/orders/${this.order.id}/`)
      this.order = data
      this.resetForm()
    },
    async saveOrder() {
      this.saving = true
      this.error = ''
      const payload = { ...this.form }
      if (!payload.contract_date) payload.contract_date = null
      try {
        await api.patch(`/api/orders/${this.order.id}/`, payload)
        await this.reloadOrder()
      } catch (error) {
        this.error = errorText(error)
      } finally {
        this.saving = false
      }
    },
    openItemCreate() {
      this.editingItem = null
      this.itemForm = {
        service: null,
        executor: null,
        quantity: 1,
        unit_price: 0,
      }
      this.itemError = ''
      this.itemDialog = true
    },
    openItemEdit(item) {
      this.editingItem = item
      this.itemForm = {
        service: item.service,
        executor: item.executor,
        quantity: Number(item.quantity),
        unit_price: Number(item.unit_price),
      }
      this.itemError = ''
      this.itemDialog = true
    },
    onServiceChange(serviceId) {
      if (this.editingItem) return
      const service = this.services.find((entry) => entry.id === serviceId)
      if (service) this.itemForm.unit_price = Number(service.price)
    },
    async saveItem() {
      this.savingItem = true
      this.itemError = ''
      try {
        const payload = { ...this.itemForm, order: this.order.id }
        if (this.editingItem) {
          await api.patch(`/api/order-items/${this.editingItem.id}/`, payload)
        } else {
          await api.post('/api/order-items/', payload)
        }
        this.itemDialog = false
        await this.reloadOrder()
      } catch (error) {
        this.itemError = errorText(error)
      } finally {
        this.savingItem = false
      }
    },
    async removeItem(item) {
      if (!window.confirm(`Удалить позицию «${item.service_name}»?`)) return
      this.itemError = ''
      try {
        await api.delete(`/api/order-items/${item.id}/`)
        await this.reloadOrder()
      } catch (error) {
        this.itemError = errorText(error)
      }
    },
  },
}
</script>
