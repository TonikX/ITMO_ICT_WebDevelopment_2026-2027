<template>
  <v-container class="mt-5">

    <v-btn to="/home" variant="text" color="primary" class="mb-4">
      <v-icon start>mdi-arrow-left</v-icon>
      На главную
    </v-btn>

    <h1 class="mb-5">
      <v-icon color="primary">mdi-handshake</v-icon>
      Аренда и приобретение животных
    </h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="success" type="success" class="mb-4">
      {{ success }}
    </v-alert>

    <v-card elevation="3">

      <v-tabs v-model="tab" color="primary" show-arrows>
        <v-tab
            v-for="(section, key) in sections"
            :key="key"
            :value="key"
        >
          {{ section.title }}
        </v-tab>
      </v-tabs>

      <div class="pa-5">

        <v-btn color="primary" class="mb-5" @click="openForm()">
          <v-icon start>mdi-plus</v-icon>
          Добавить запись
        </v-btn>

        <v-data-table
            :headers="headers"
            :items="records[tab]"
            :loading="loading"
            no-data-text="Записи отсутствуют"
            items-per-page-text="Записей на странице"
        >

          <template
              v-for="field in sections[tab].fields"
              :key="field.key"
              v-slot:[`item.${field.key}`]="{ item }"
          >
            {{ displayValue(field, item[field.key]) }}
          </template>

          <template #item.status="{ item }">
            <v-chip
                :color="getStatus(item) === 'Активная'
                    ? 'success' : 'grey'"
            >
              {{ getStatus(item) }}
            </v-chip>
          </template>

          <template #item.actions="{ item }">

            <v-btn
                icon="mdi-pencil"
                color="primary"
                variant="text"
                @click="openForm(item)"
            />

            <v-btn
                icon="mdi-delete"
                color="error"
                variant="text"
                @click="removeItem(item)"
            />

          </template>

        </v-data-table>

      </div>

    </v-card>

    <v-dialog v-model="dialog" max-width="650">

      <v-card class="pa-6">

        <h2 class="mb-5">
          {{ form.id ? 'Редактирование записи' : 'Добавление записи' }}
        </h2>

        <v-alert v-if="formError" type="error" class="mb-4">
          {{ formError }}
        </v-alert>

        <v-form @submit.prevent="saveItem">

          <template
              v-for="field in sections[tab].fields"
              :key="field.key"
          >

            <v-select
                v-if="field.source"
                v-model="form[field.key]"
                :items="records[field.source]"
                item-title="name"
                item-value="id"
                :label="field.label"
                variant="outlined"
                required
            />

            <v-text-field
                v-else
                v-model="form[field.key]"
                :label="field.label"
                :type="field.type || 'text'"
                :min="field.type === 'number' ? 0 : undefined"
                :step="field.type === 'number' ? '0.01' : undefined"
                variant="outlined"
                required
            />

          </template>

          <v-btn
              color="primary"
              type="submit"
              class="mr-3"
              :loading="saving"
          >
            Сохранить
          </v-btn>

          <v-btn variant="outlined" @click="dialog = false">
            Отмена
          </v-btn>

        </v-form>

      </v-card>

    </v-dialog>

  </v-container>
</template>

<script>
import api from '../api'

export default {
  data() {
    return {
      tab: 'zoos',

      records: {
        zoos: [],
        leases: [],
        organizations: [],
        purchases: [],
        animals: []
      },

      sections: {
        zoos: {
          title: 'Зоопарки',
          endpoint: '/api/zoos/',
          fields: [
            { key: 'name', label: 'Название зоопарка' },
            { key: 'location', label: 'Местоположение' }
          ]
        },

        leases: {
          title: 'Аренда',
          endpoint: '/api/animal-leases/',
          fields: [
            {
              key: 'animal',
              label: 'Животное',
              source: 'animals'
            },
            {
              key: 'owner_zoo',
              label: 'Зоопарк-владелец',
              source: 'zoos'
            },
            {
              key: 'renter_zoo',
              label: 'Зоопарк-арендатор',
              source: 'zoos'
            },
            {
              key: 'start_date',
              label: 'Дата начала',
              type: 'date'
            },
            {
              key: 'end_date',
              label: 'Дата окончания',
              type: 'date'
            },
            {
              key: 'cost',
              label: 'Стоимость аренды',
              type: 'number'
            }
          ]
        },

        organizations: {
          title: 'Организации',
          endpoint: '/api/organizations/',
          fields: [
            { key: 'name', label: 'Название организации' }
          ]
        },

        purchases: {
          title: 'Приобретение',
          endpoint: '/api/animal-purchases/',
          fields: [
            {
              key: 'animal',
              label: 'Животное',
              source: 'animals'
            },
            {
              key: 'seller',
              label: 'Организация-продавец',
              source: 'organizations'
            },
            {
              key: 'acquisition_date',
              label: 'Дата приобретения',
              type: 'date'
            }
          ]
        }
      },

      form: {},
      dialog: false,
      loading: false,
      saving: false,
      error: '',
      success: '',
      formError: ''
    }
  },

  computed: {
    headers() {
      const result = [
        { title: 'Номер', key: 'id' },

        ...this.sections[this.tab].fields.map(field => ({
          title: field.label,
          key: field.key
        }))
      ]

      if (this.tab === 'leases') {
        result.push({
          title: 'Статус',
          key: 'status',
          sortable: false
        })
      }

      result.push({
        title: 'Действия',
        key: 'actions',
        sortable: false
      })

      return result
    }
  },

  methods: {
    displayValue(field, value) {
      if (field.source) {
        return this.records[field.source]
            .find(item => item.id === value)?.name || '—'
      }

      if (field.key === 'cost') {
        return Number(value).toLocaleString('ru-RU', {
          minimumFractionDigits: 2,
          maximumFractionDigits: 2
        })
      }

      return value ?? '—'
    },

    getStatus(item) {
      const today = new Date().toLocaleDateString('sv-SE')

      if (item.start_date > today) {
        return 'Запланированная'
      }

      if (item.end_date <= today) {
        return 'Завершённая'
      }

      return 'Активная'
    },

    async getList(url) {
      const response = await api.get(url)
      return response.data.results || response.data
    },

    async loadData() {
      this.loading = true
      this.error = ''

      try {
        await Promise.all(
            Object.entries(this.sections).map(async ([key, section]) => {
              this.records[key] = await this.getList(section.endpoint)
            })
        )

        this.records.animals = await this.getList('/api/animals/')

      } catch (e) {
        this.error = 'Не удалось загрузить данные'
        console.error(e)
      } finally {
        this.loading = false
      }
    },

    openForm(item = null) {
      this.formError = ''
      this.form = {}

      if (item) {
        this.form.id = item.id
      }

      for (const field of this.sections[this.tab].fields) {
        this.form[field.key] =
            item?.[field.key] ?? (field.source ? null : '')
      }

      this.dialog = true
    },

    async saveItem() {
      this.formError = ''
      this.success = ''

      const { id, ...data } = this.form

      if (this.tab === 'leases') {

        if (data.owner_zoo === data.renter_zoo) {
          this.formError = 'Владелец и арендатор должны различаться'
          return
        }

        if (data.end_date <= data.start_date) {
          this.formError = 'Дата окончания должна быть позже даты начала'
          return
        }

        if (
            data.cost === '' ||
            !Number.isFinite(Number(data.cost)) ||
            Number(data.cost) < 0
        ) {
          this.formError = 'Укажите корректную стоимость аренды'
          return
        }
      }

      this.saving = true

      try {
        const url = this.sections[this.tab].endpoint

        if (id) {
          await api.patch(`${url}${id}/`, data)
        } else {
          await api.post(url, data)
        }

        this.dialog = false
        this.success = 'Данные успешно сохранены'

        await this.loadData()

      } catch (e) {
        this.formError = e.response?.data
            ? JSON.stringify(e.response.data)
            : 'Ошибка сохранения данных'
      } finally {
        this.saving = false
      }
    },

    async removeItem(item) {
      if (!confirm('Удалить выбранную запись?')) {
        return
      }

      this.error = ''
      this.success = ''

      try {
        await api.delete(
            `${this.sections[this.tab].endpoint}${item.id}/`
        )

        this.success = 'Запись удалена'

        await this.loadData()

      } catch (e) {
        this.error = 'Не удалось удалить запись. Возможно, существуют связанные данные.'
      }
    }
  },

  mounted() {
    this.loadData()
  }
}
</script>