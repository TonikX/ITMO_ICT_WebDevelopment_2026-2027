<template>
  <v-container class="mt-5">

    <v-btn to="/home" variant="text" color="primary" class="mb-4">
      <v-icon start>mdi-arrow-left</v-icon>
      На главную
    </v-btn>

    <h1 class="mb-5">
      <v-icon color="primary">mdi-paw</v-icon>
      Учёт животных
    </h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="success" type="success" class="mb-4">
      {{ success }}
    </v-alert>

    <v-card class="pa-5" elevation="3">

      <v-row>
        <v-col cols="12" md="4">
          <v-text-field
              v-model="search"
              label="Поиск по имени"
              prepend-inner-icon="mdi-magnify"
              variant="outlined"
              clearable
          />
        </v-col>

        <v-col cols="12" md="4">
          <v-select
              v-model="speciesFilter"
              :items="species"
              item-title="name"
              item-value="id"
              label="Вид животного"
              variant="outlined"
              clearable
          />
        </v-col>

        <v-col cols="12" md="4">
          <v-select
              v-model="departmentFilter"
              :items="departments"
              item-title="name"
              item-value="id"
              label="Отдел"
              variant="outlined"
              clearable
          />
        </v-col>
      </v-row>
      <v-btn
            color="secondary"
            variant="outlined"
            to="/species"
            class="mb-5 mr-3"
        >
          <v-icon start>mdi-format-list-bulleted</v-icon>
          Справочник видов
        </v-btn>
      <v-btn color="primary" class="mb-5" @click="openForm()">
        <v-icon start>mdi-plus</v-icon>
        Добавить животное
      </v-btn>

      <v-data-table
          :headers="headers"
          :items="filteredAnimals"
          :loading="loading"
          no-data-text="Животные не найдены"
          items-per-page-text="Записей на странице"
      >

        <template #item.species="{ item }">
          {{ getName(species, item.species) }}
        </template>

        <template #item.habitat="{ item }">
          {{ getName(habitats, item.habitat) }}
        </template>

        <template #item.department="{ item }">
          {{ getName(departments, item.department) }}
        </template>

        <template #item.actions="{ item }">
        <v-btn
            icon="mdi-eye"
            color="primary"
            variant="text"
            :to="`/animals/${item.id}`"
        />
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
              @click="deleteAnimal(item)"
          />

        </template>

      </v-data-table>

    </v-card>

    <v-dialog v-model="dialog" max-width="600">

      <v-card class="pa-5">

        <h2 class="mb-5">
          {{ form.id ? 'Редактирование животного' : 'Добавление животного' }}
        </h2>

        <v-alert v-if="formError" type="error" class="mb-4">
          {{ formError }}
        </v-alert>

        <v-form @submit.prevent="saveAnimal">

          <v-text-field
              v-model="form.name"
              label="Имя животного"
              variant="outlined"
              required
          />

          <v-text-field
              v-model="form.birth_date"
              label="Дата рождения"
              type="date"
              variant="outlined"
              required
          />

          <v-select
              v-model="form.gender"
              :items="['Самец', 'Самка']"
              label="Пол"
              variant="outlined"
              required
          />

          <v-select
              v-model="form.species"
              :items="species"
              item-title="name"
              item-value="id"
              label="Вид"
              variant="outlined"
              required
          />

          <v-select
              v-model="form.habitat"
              :items="habitats"
              item-title="name"
              item-value="id"
              label="Зона обитания"
              variant="outlined"
              required
          />

          <v-select
              v-model="form.department"
              :items="departments"
              item-title="name"
              item-value="id"
              label="Отдел"
              variant="outlined"
              required
          />

          <v-btn color="primary" type="submit" class="mr-3">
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
      animals: [],
      species: [],
      habitats: [],
      departments: [],

      search: '',
      speciesFilter: null,
      departmentFilter: null,

      loading: false,
      dialog: false,
      error: '',
      success: '',
      formError: '',

      form: {},

      headers: [
        { title: 'Номер', key: 'id' },
        { title: 'Имя', key: 'name' },
        { title: 'Дата рождения', key: 'birth_date' },
        { title: 'Пол', key: 'gender' },
        { title: 'Вид', key: 'species' },
        { title: 'Зона обитания', key: 'habitat' },
        { title: 'Отдел', key: 'department' },
        { title: 'Действия', key: 'actions', sortable: false }
      ]
    }
  },

  computed: {
    filteredAnimals() {
      return this.animals.filter(animal => {

        const matchesSearch = animal.name.toLowerCase()
            .includes((this.search || '').toLowerCase())

        const matchesSpecies = !this.speciesFilter ||
            animal.species === this.speciesFilter

        const matchesDepartment = !this.departmentFilter ||
            animal.department === this.departmentFilter

        return matchesSearch && matchesSpecies && matchesDepartment
      })
    }
  },

  methods: {
    getName(items, id) {
      return items.find(item => item.id === id)?.name || '—'
    },

    getList(response) {
      return response.data.results || response.data
    },

    async loadData() {
      this.loading = true
      this.error = ''

      try {
        const [animals, species, habitats, departments] =
            await Promise.all([
              api.get('/api/animals/'),
              api.get('/api/species/'),
              api.get('/api/habitat-zones/'),
              api.get('/api/departments/')
            ])

        this.animals = this.getList(animals)
        this.species = this.getList(species)
        this.habitats = this.getList(habitats)
        this.departments = this.getList(departments)

      } catch (e) {
        this.error = 'Не удалось загрузить данные'
        console.error(e)
      } finally {
        this.loading = false
      }
    },

    openForm(animal = null) {
      this.formError = ''

      this.form = animal ? { ...animal } : {
        name: '',
        birth_date: '',
        gender: '',
        species: null,
        habitat: null,
        department: null
      }

      this.dialog = true
    },

    async saveAnimal() {
      this.formError = ''
      this.success = ''

      const { id, ...data } = this.form

      try {
        if (id) {
          await api.patch(`/api/animals/${id}/`, data)
          this.success = 'Данные животного обновлены'
        } else {
          await api.post('/api/animals/', data)
          this.success = 'Животное успешно добавлено'
        }

        this.dialog = false
        await this.loadData()

      } catch (e) {
        this.formError = e.response?.data
            ? JSON.stringify(e.response.data)
            : 'Ошибка сохранения данных'
      }
    },

    async deleteAnimal(animal) {
      if (!confirm(`Удалить животное «${animal.name}»?`)) {
        return
      }

      this.success = ''

      try {
        await api.delete(`/api/animals/${animal.id}/`)
        this.success = 'Животное удалено'
        await this.loadData()

      } catch (e) {
        this.error = 'Не удалось удалить животное. Возможно, существуют связанные записи.'
      }
    }
  },

  mounted() {
    this.loadData()
  }
}
</script>