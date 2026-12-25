<template>
  <div>
    <v-btn to="/applications" variant="text" class="mb-4">
      К списку заявок
    </v-btn>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <template v-if="application">
      <v-card class="pa-4 mb-6">
        <h1 class="mb-4">Заявка №{{ application.id }}</h1>

        <p>Заказчик: {{ clientName }}</p>
        <p>Статус: {{ statusName(application.status) }}</p>
        <p>Дата оформления: {{ application.created_on }}</p>
        <p>Дата согласования: {{ application.agreed_on || '—' }}</p>
        <h2 class="mt-4">Итого: {{ total }} руб.</h2>

        <div class="mt-4">
          <v-btn
            v-if="application.status === 'new'"
            color="primary"
            :disabled="busy"
            @click="changeStatus('approve')"
          >
            Согласовать
          </v-btn>

          <v-btn
            v-if="application.status === 'approved'"
            color="primary"
            :disabled="busy"
            @click="changeStatus('issue-payment')"
          >
            Выставить платёжное поручение
          </v-btn>

          <v-btn
            v-if="canCancel"
            color="error"
            class="ml-2"
            :disabled="busy"
            @click="changeStatus('cancel')"
          >
            Отменить заявку
          </v-btn>
        </div>
      </v-card>

      <v-card v-if="application.status === 'new'" class="pa-4 mb-6">
        <h2 class="mb-4">
          {{ editingId ? 'Изменение позиции' : 'Добавление позиции' }}
        </h2>

        <v-form @submit.prevent="saveItem">
          <v-select
            v-model="form.service"
            :items="services"
            item-title="name"
            item-value="id"
            label="Услуга"
            @update:model-value="setPrice"
          />

          <v-select
            v-model="form.employee"
            :items="employees"
            :item-title="employeeTitle"
            item-value="id"
            label="Исполнитель"
          />

          <v-text-field
            v-model="form.quantity"
            label="Количество"
            type="number"
            min="0.01"
            step="0.01"
          />

          <v-text-field
            v-model="form.unit_price"
            label="Согласованная цена за единицу"
            type="number"
            min="0"
            step="0.01"
          />

          <v-select
            v-model="form.materials"
            :items="materials"
            item-title="name"
            item-value="id"
            label="Материалы"
            multiple
            chips
          />

          <v-btn color="primary" type="submit" :disabled="busy">
            Сохранить позицию
          </v-btn>

          <v-btn variant="text" @click="resetForm">
            Очистить
          </v-btn>
        </v-form>
      </v-card>

      <v-card class="pa-4">
        <h2 class="mb-4">Позиции заявки</h2>

        <v-table>
          <thead>
            <tr>
              <th>Услуга</th>
              <th>Исполнитель и контакты</th>
              <th>Количество</th>
              <th>Цена</th>
              <th>Материалы</th>
              <th>Стоимость</th>
              <th v-if="application.status === 'new'">Действия</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="item in application.items" :key="item.id">
              <td>{{ item.service_details.name }}</td>
              <td>{{ employeeInfo(item.employee) }}</td>
              <td>{{ item.quantity }} {{ item.service_details.unit }}</td>
              <td>{{ item.unit_price }}</td>
              <td>{{ materialNames(item.materials) }}</td>
              <td>{{ itemTotal(item) }}</td>

              <td v-if="application.status === 'new'">
                <v-btn size="small" @click="editItem(item)">
                  Изменить
                </v-btn>

                <v-btn
                  size="small"
                  color="error"
                  variant="text"
                  :disabled="busy"
                  @click="deleteItem(item.id)"
                >
                  Удалить
                </v-btn>
              </td>
            </tr>
          </tbody>
        </v-table>

        <p v-if="!application.items.length" class="mt-4">
          В заявке пока нет позиций
        </p>
      </v-card>
    </template>
  </div>
</template>

<script>
import api from '@/api'

export default {
  data() {
    return {
      application: null,
      clients: [],
      services: [],
      employees: [],
      materials: [],
      editingId: null,
      busy: false,
      error: '',

      form: {
        service: null,
        employee: null,
        quantity: 1,
        unit_price: '',
        materials: []
      }
    }
  },

  computed: {
    applicationId() {
      return this.$route.params.id
    },

    clientName() {
      const client = this.clients.find(
        client => client.id === this.application.client
      )

      return client ? client.name : this.application.client
    },

    total() {
      const sum = this.application.items.reduce(
        (sum, item) => sum + Number(item.quantity) * Number(item.unit_price),
        0
      )

      return sum.toFixed(2)
    },

    canCancel() {
      return ['new', 'approved', 'awaiting_payment'].includes(
        this.application.status
      )
    }
  },

  methods: {
    async loadData() {
      try {
        this.error = ''

        this.application = (
          await api.get(`applications/${this.applicationId}/`)
        ).data

        this.clients = (await api.get('clients/')).data
        this.services = (await api.get('services/')).data
        this.employees = (await api.get('employees/')).data
        this.materials = (await api.get('materials/')).data

      } catch (error) {
        this.error = 'Не удалось загрузить карточку заявки'
      }
    },

    setPrice(id) {
      const service = this.services.find(service => service.id === id)

      if (service) {
        this.form.unit_price = service.list_price
      }
    },

    async saveItem() {
      this.busy = true
      this.error = ''

      try {
        const url = `applications/${this.applicationId}/items/`

        if (this.editingId) {
          await api.patch(`${url}${this.editingId}/`, this.form)
        } else {
          await api.post(url, this.form)
        }

        this.resetForm()
        await this.loadData()

      } catch (error) {
        this.error = JSON.stringify(error.response?.data)
          || 'Не удалось сохранить позицию'
      } finally {
        this.busy = false
      }
    },

    editItem(item) {
      this.editingId = item.id

      this.form = {
        service: item.service,
        employee: item.employee,
        quantity: item.quantity,
        unit_price: item.unit_price,
        materials: [...item.materials]
      }
    },

    resetForm() {
      this.editingId = null

      this.form = {
        service: null,
        employee: null,
        quantity: 1,
        unit_price: '',
        materials: []
      }
    },

    async deleteItem(id) {
      if (!confirm('Удалить позицию?')) {
        return
      }

      try {
        this.busy = true

        await api.delete(
          `applications/${this.applicationId}/items/${id}/`
        )

        this.resetForm()
        await this.loadData()

      } catch (error) {
        this.error = 'Не удалось удалить позицию'
      } finally {
        this.busy = false
      }
    },

    async changeStatus(action) {
      if (action === 'cancel' && !confirm('Отменить заявку?')) {
        return
      }

      this.busy = true
      this.error = ''

      try {
        await api.post(
          `applications/${this.applicationId}/${action}/`
        )

        await this.loadData()

      } catch (error) {
        this.error = JSON.stringify(error.response?.data)
          || 'Не удалось изменить статус'
      } finally {
        this.busy = false
      }
    },

    employeeTitle(employee) {
      return `${employee.first_name} ${employee.last_name}`
    },

    employeeInfo(id) {
      const employee = this.employees.find(
        employee => employee.id === id
      )

      if (!employee) {
        return id
      }

      return `${this.employeeTitle(employee)}, ${employee.phone}, ${employee.email}`
    },

    materialNames(ids) {
      return this.materials
        .filter(material => ids.includes(material.id))
        .map(material => material.name)
        .join(', ') || '—'
    },

    itemTotal(item) {
      return (Number(item.quantity) * Number(item.unit_price)).toFixed(2)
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
    this.loadData()
  }
}
</script>