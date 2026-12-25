<template>
  <div>
    <h1 class="mb-4">Прайс-лист и справочники</h1>

    <v-btn-toggle
      v-model="directory"
      mandatory
      color="primary"
      class="mb-4"
    >
      <v-btn value="services">Услуги</v-btn>
      <v-btn value="service-types">Категории</v-btn>
      <v-btn value="employees">Сотрудники</v-btn>
      <v-btn value="materials">Материалы</v-btn>
    </v-btn-toggle>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="pa-4 mb-6">
      <h2 class="mb-4">
        {{ editingId ? 'Редактирование записи' : 'Новая запись' }}
      </h2>

      <v-form @submit.prevent="saveRecord">
        <template v-for="field in fields" :key="field.key">

          <v-select
            v-if="field.key === 'service_type'"
            v-model="form[field.key]"
            :items="categories"
            item-title="name"
            item-value="id"
            label="Категория услуги"
          />

          <v-text-field
            v-else
            v-model="form[field.key]"
            :label="field.label"
            :type="field.type || 'text'"
          />

        </template>

        <v-btn color="primary" type="submit">
          Сохранить
        </v-btn>

        <v-btn variant="text" @click="resetForm">
          Очистить
        </v-btn>
      </v-form>
    </v-card>

    <v-card class="pa-4">
      <v-select
        v-if="directory === 'services'"
        v-model="selectedCategory"
        :items="categories"
        item-title="name"
        item-value="id"
        label="Фильтр по категории"
        clearable
      />

      <v-table>
        <thead>
          <tr>
            <th v-for="field in fields" :key="field.key">
              {{ field.label }}
            </th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="record in visibleRecords" :key="record.id">
            <td v-for="field in fields" :key="field.key">
              {{
                field.key === 'service_type'
                  ? categoryName(record.service_type)
                  : record[field.key]
              }}
            </td>

            <td>
              <v-btn size="small" @click="editRecord(record)">
                Изменить
              </v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>

      <p v-if="!visibleRecords.length" class="mt-4">
        Нет записей
      </p>
    </v-card>
  </div>
</template>

<script>
import api from '@/api'

export default {
  data() {
    return {
      directory: 'services',
      records: [],
      categories: [],
      selectedCategory: null,
      editingId: null,
      form: {},
      error: '',

      directoryFields: {
        services: [
          { key: 'service_type', label: 'Категория' },
          { key: 'code', label: 'Код услуги' },
          { key: 'name', label: 'Название' },
          { key: 'unit', label: 'Единица измерения' },
          { key: 'list_price', label: 'Цена', type: 'number' }
        ],

        'service-types': [
          { key: 'name', label: 'Название категории' }
        ],

        employees: [
          { key: 'first_name', label: 'Имя' },
          { key: 'last_name', label: 'Фамилия' },
          { key: 'phone', label: 'Телефон' },
          { key: 'email', label: 'Email', type: 'email' }
        ],

        materials: [
          { key: 'name', label: 'Название материала' }
        ]
      }
    }
  },

  computed: {
    fields() {
      return this.directoryFields[this.directory]
    },

    visibleRecords() {
      if (this.directory === 'services' && this.selectedCategory) {
        return this.records.filter(
          record => record.service_type === this.selectedCategory
        )
      }

      return this.records
    }
  },

  watch: {
    directory() {
      this.selectedCategory = null
      this.resetForm()
      this.loadRecords()
    }
  },

  methods: {
    async loadRecords() {
      this.error = ''

      try {
        const response = await api.get(`${this.directory}/`)
        this.records = response.data

        const categoriesResponse = await api.get('service-types/')
        this.categories = categoriesResponse.data
      } catch (error) {
        this.error = 'Не удалось загрузить справочник'
      }
    },

    async saveRecord() {
      this.error = ''

      try {
        if (this.editingId) {
          await api.patch(
            `${this.directory}/${this.editingId}/`,
            this.form
          )
        } else {
          await api.post(`${this.directory}/`, this.form)
        }

        this.resetForm()
        await this.loadRecords()

      } catch (error) {
        this.error = JSON.stringify(error.response?.data)
          || 'Ошибка сохранения'
      }
    },

    editRecord(record) {
      this.editingId = record.id
      this.form = {}

      for (const field of this.fields) {
        this.form[field.key] = record[field.key]
      }
    },

    resetForm() {
      this.editingId = null
      this.form = {}

      for (const field of this.fields) {
        this.form[field.key] = ''
      }
    },

    categoryName(id) {
      const category = this.categories.find(
        category => category.id === id
      )

      return category ? category.name : id
    }
  },

  mounted() {
    this.resetForm()
    this.loadRecords()
  }
}
</script>