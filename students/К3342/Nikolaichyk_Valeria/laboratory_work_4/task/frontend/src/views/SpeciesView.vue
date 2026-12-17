<template>
  <v-container class="mt-5">

    <v-btn to="/animals" variant="text" color="primary" class="mb-4">
      <v-icon start>mdi-arrow-left</v-icon>
      К списку животных
    </v-btn>

    <h1 class="mb-5">Справочник видов животных</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="success" type="success" class="mb-4">
      {{ success }}
    </v-alert>

    <v-card class="pa-5" elevation="3">

      <v-text-field
          v-model="search"
          label="Поиск вида"
          prepend-inner-icon="mdi-magnify"
          variant="outlined"
          clearable
      />

      <v-btn color="primary" class="mb-4" @click="openForm()">
        <v-icon start>mdi-plus</v-icon>
        Добавить вид
      </v-btn>

      <v-data-table
          :headers="headers"
          :items="species"
          :search="search || ''"
          :loading="loading"
          no-data-text="Виды отсутствуют"
      >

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

    </v-card>

    <v-dialog v-model="dialog" max-width="500">

      <v-card class="pa-6">

        <h2 class="mb-5">
          {{ form.id ? 'Редактирование вида' : 'Добавление вида' }}
        </h2>

        <v-alert v-if="formError" type="error" class="mb-4">
          {{ formError }}
        </v-alert>

        <v-form @submit.prevent="saveItem">

          <v-text-field
              v-model="form.name"
              label="Название вида"
              variant="outlined"
              required
          />

          <v-combobox
              v-model="form.category"
              :items="categories"
              label="Категория животных"
              variant="outlined"
              required
          />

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
      species: [],
      search: '',
      dialog: false,
      loading: false,
      saving: false,

      error: '',
      success: '',
      formError: '',

      form: {},

      headers: [
        { title: 'Номер', key: 'id' },
        { title: 'Название вида', key: 'name' },
        { title: 'Категория', key: 'category' },
        { title: 'Действия', key: 'actions', sortable: false }
      ]
    }
  },

  computed: {
    categories() {
      return [...new Set([
        'Хищники',
        'Птицы',
        'Рептилии',
        'Зайцеобразные',
        'Приматы',
        'Копытные',
        ...this.species.map(item => item.category)
      ])]
    }
  },

  methods: {
    async loadData() {
      this.loading = true
      this.error = ''

      try {
        const response = await api.get('/api/species/')
        this.species = response.data.results || response.data
      } catch (e) {
        this.error = 'Не удалось загрузить справочник'
      } finally {
        this.loading = false
      }
    },

    openForm(item = null) {
      this.formError = ''

      this.form = item ? { ...item } : {
        name: '',
        category: ''
      }

      this.dialog = true
    },

    async saveItem() {
      this.formError = ''
      this.success = ''

      const { id, ...data } = this.form

      if (!data.name?.trim() || !data.category?.trim()) {
        this.formError = 'Заполните все поля'
        return
      }

      this.saving = true

      try {
        if (id) {
          await api.patch(`/api/species/${id}/`, data)
        } else {
          await api.post('/api/species/', data)
        }

        this.dialog = false
        this.success = 'Данные успешно сохранены'
        await this.loadData()

      } catch (e) {
        this.formError = e.response?.data
            ? JSON.stringify(e.response.data)
            : 'Ошибка сохранения'
      } finally {
        this.saving = false
      }
    },

    async removeItem(item) {
      if (!confirm(`Удалить вид «${item.name}»?`)) {
        return
      }

      this.error = ''
      this.success = ''

      try {
        await api.delete(`/api/species/${item.id}/`)
        this.success = 'Вид удалён'
        await this.loadData()
      } catch (e) {
        this.error = 'Не удалось удалить вид. Возможно, он используется в записях животных.'
      }
    }
  },

  mounted() {
    this.loadData()
  }
}
</script>