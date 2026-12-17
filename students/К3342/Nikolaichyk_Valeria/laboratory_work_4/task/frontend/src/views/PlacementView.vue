<template>
  <v-container class="mt-5">

    <v-btn to="/home" variant="text" color="primary" class="mb-4">
      <v-icon start>mdi-arrow-left</v-icon>
      На главную
    </v-btn>

    <h1 class="mb-5">
      <v-icon color="primary">mdi-home-group</v-icon>
      Размещение животных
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
           <AnimalTransfer
                v-if="tab === 'placements'"
                :animals="records.animals"
                :enclosures="records.enclosures"
                :buildings="records.buildings"
                :departments="records.departments"
                :placements="records.placements"
                @transferred="handleTransfer"
            />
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
                :items="getOptions(field)"
                item-title="name"
                item-value="id"
                :label="field.label"
                variant="outlined"
                required
            />

            <v-checkbox
                v-else-if="field.type === 'boolean'"
                v-model="form[field.key]"
                :label="field.label"
                color="primary"
            />

            <v-textarea
                v-else-if="field.type === 'textarea' || field.type === 'json'"
                v-model="form[field.key]"
                :label="field.label"
                variant="outlined"
            />

            <v-text-field
                v-else
                v-model="form[field.key]"
                :label="field.label"
                :type="field.type || 'text'"
                :required="field.required !== false"
                variant="outlined"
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
import AnimalTransfer from '../components/AnimalTransfer.vue'
export default {
  components: {
    AnimalTransfer
  },

  data() {
    return {
      tab: 'departments',

      records: {
        departments: [],
        buildings: [],
        enclosures: [],
        habitats: [],
        placements: [],
        animals: []
      },

      sections: {
        departments: {
          title: 'Отделы',
          endpoint: '/api/departments/',
          fields: [
            { key: 'name', label: 'Название отдела' }
          ]
        },

        buildings: {
          title: 'Здания',
          endpoint: '/api/buildings/',
          fields: [
            { key: 'name', label: 'Название здания' },
            { key: 'department', label: 'Отдел', source: 'departments' }
          ]
        },

        enclosures: {
          title: 'Вольеры',
          endpoint: '/api/enclosures/',
          fields: [
            { key: 'name', label: 'Название вольера' },
            { key: 'building', label: 'Здание', source: 'buildings' },
            { key: 'is_communal', label: 'Общий вольер', type: 'boolean' },
            { key: 'is_isolated', label: 'Изолированный', type: 'boolean' },
            { key: 'additional_parameters', label: 'Дополнительные параметры (JSON)', type: 'json' }
          ]
        },

        habitats: {
          title: 'Зоны обитания',
          endpoint: '/api/habitat-zones/',
          fields: [
            { key: 'name', label: 'Название' },
            { key: 'continent', label: 'Материк' },
            { key: 'country', label: 'Страна' },
            { key: 'description', label: 'Характеристика', type: 'textarea' }
          ]
        },

        placements: {
          title: 'Размещение животных',
          endpoint: '/api/animal-enclosures/',
          fields: [
            { key: 'animal', label: 'Животное', source: 'animals' },
            { key: 'enclosure', label: 'Вольер', source: 'enclosures' },
            { key: 'start_date', label: 'Дата заселения', type: 'date' },
            { key: 'end_date', label: 'Дата выселения', type: 'date', required: false }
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
      return [
        { title: 'Номер', key: 'id' },

        ...this.sections[this.tab].fields.map(field => ({
          title: field.label,
          key: field.key
        })),

        { title: 'Действия', key: 'actions', sortable: false }
      ]
    }
  },

  methods: {
    async handleTransfer() {
      this.error = ''
      this.success = 'Животное успешно переселено'
      await this.loadData()
    },
    displayValue(field, value) {
      if (field.source) {
        return this.records[field.source]
            .find(item => item.id === value)?.name || '—'
      }

      if (field.type === 'boolean') {
        return value ? 'Да' : 'Нет'
      }

      if (field.type === 'json') {
        return JSON.stringify(value || {})
      }

      return value || '—'
    },

    getOptions(field) {
      if (
          this.tab === 'placements' &&
          field.key === 'enclosure' &&
          this.form.animal
      ) {
        const animal = this.records.animals.find(
            item => item.id === this.form.animal
        )

        return this.records.enclosures.filter(enclosure => {
          const building = this.records.buildings.find(
              item => item.id === enclosure.building
          )

          return building?.department === animal?.department
        })
      }

      return this.records[field.source]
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

        if (field.type === 'json') {
          this.form[field.key] = JSON.stringify(
              item?.[field.key] || {}, null, 2
          )

        } else if (field.type === 'boolean') {
          this.form[field.key] = item?.[field.key] || false

        } else if (field.source) {
          this.form[field.key] = item?.[field.key] || null

        } else {
          this.form[field.key] = item?.[field.key] || ''
        }
      }

      this.dialog = true
    },

    async saveItem() {
      this.formError = ''
      this.success = ''

      const { id, ...data } = this.form

      if (this.tab === 'enclosures') {
        try {
          data.additional_parameters = JSON.parse(
              data.additional_parameters || '{}'
          )

          if (
              !data.additional_parameters ||
              typeof data.additional_parameters !== 'object' ||
              Array.isArray(data.additional_parameters)
          ) {
            throw new Error('Invalid JSON')
          }

        } catch {
          this.formError = 'Введите корректные параметры в формате JSON'
          return
        }
      }

      if (this.tab === 'placements') {
        data.end_date = data.end_date || null

        if (data.end_date && data.end_date <= data.start_date) {
          this.formError = 'Дата выселения должна быть позже даты заселения'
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