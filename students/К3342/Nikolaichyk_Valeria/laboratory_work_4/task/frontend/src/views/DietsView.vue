<template>
  <v-container class="mt-5">

    <v-btn to="/home" variant="text" color="primary" class="mb-4">
      <v-icon start>mdi-arrow-left</v-icon>
      На главную
    </v-btn>

    <h1 class="mb-5">
      <v-icon color="primary">mdi-food-apple</v-icon>
      Управление кормлением
    </h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="success" type="success" class="mb-4">
      {{ success }}
    </v-alert>

    <v-card elevation="3">

      <v-tabs v-model="tab" color="primary">
        <v-tab value="diets">Рационы</v-tab>
        <v-tab value="types">Типы рационов</v-tab>
        <v-tab value="history">История кормления</v-tab>
      </v-tabs>

      <v-window v-model="tab">

        <!-- Рационы -->

        <v-window-item value="diets">
          <div class="pa-5">

            <v-btn color="primary" class="mb-4"
                   @click="openForm('diet')">
              <v-icon start>mdi-plus</v-icon>
              Добавить рацион
            </v-btn>

            <v-table>
              <thead>
              <tr>
                <th>Номер</th>
                <th>Название</th>
                <th>Тип</th>
                <th>Состав</th>
                <th>Действия</th>
              </tr>
              </thead>

              <tbody>
              <tr v-for="diet in diets" :key="diet.id">
                <td>{{ diet.id }}</td>
                <td>{{ diet.name }}</td>
                <td>{{ getName(types, diet.diet_type) }}</td>
                <td>{{ diet.contents }}</td>
                <td>
                  <v-btn icon="mdi-pencil"
                         variant="text"
                         color="primary"
                         @click="openForm('diet', diet)"/>

                  <v-btn icon="mdi-delete"
                         variant="text"
                         color="error"
                         @click="removeItem('diet', diet)"/>
                </td>
              </tr>
              </tbody>
            </v-table>

            <p v-if="!diets.length" class="text-grey mt-4">
              Рационы отсутствуют
            </p>

          </div>
        </v-window-item>

        <!-- Типы рационов -->

        <v-window-item value="types">
          <div class="pa-5">

            <v-btn color="primary" class="mb-4"
                   @click="openForm('type')">
              <v-icon start>mdi-plus</v-icon>
              Добавить тип
            </v-btn>

            <v-table>
              <thead>
              <tr>
                <th>Номер</th>
                <th>Название</th>
                <th>Действия</th>
              </tr>
              </thead>

              <tbody>
              <tr v-for="type in types" :key="type.id">
                <td>{{ type.id }}</td>
                <td>{{ type.name }}</td>
                <td>
                  <v-btn icon="mdi-pencil"
                         color="primary"
                         variant="text"
                         @click="openForm('type', type)"/>

                  <v-btn icon="mdi-delete"
                         color="error"
                         variant="text"
                         @click="removeItem('type', type)"/>
                </td>
              </tr>
              </tbody>
            </v-table>

          </div>
        </v-window-item>

        <!-- История кормления -->

        <v-window-item value="history">
          <div class="pa-5">

            <v-btn color="primary" class="mb-4"
                   @click="openForm('history')">
              <v-icon start>mdi-plus</v-icon>
              Назначить рацион
            </v-btn>

            <v-table>
              <thead>
              <tr>
                <th>Животное</th>
                <th>Рацион</th>
                <th>Дата начала</th>
                <th>Дата окончания</th>
                <th>Статус</th>
                <th>Действия</th>
              </tr>
              </thead>

              <tbody>
              <tr v-for="item in history" :key="item.id">
                <td>{{ getName(animals, item.animal) }}</td>
                <td>{{ getName(diets, item.diet) }}</td>
                <td>{{ item.start_date }}</td>
                <td>{{ item.end_date || '—' }}</td>

                <td>
                  <v-chip :color="getStatus(item) === 'Активный'
                      ? 'success' : 'grey'">
                    {{ getStatus(item) }}
                  </v-chip>
                </td>

                <td>
                  <v-btn icon="mdi-pencil"
                         variant="text"
                         color="primary"
                         @click="openForm('history', item)"/>

                  <v-btn icon="mdi-delete"
                         variant="text"
                         color="error"
                         @click="removeItem('history', item)"/>
                </td>
              </tr>
              </tbody>
            </v-table>

          </div>
        </v-window-item>

      </v-window>

    </v-card>

    <!-- Форма добавления и редактирования -->

    <v-dialog v-model="dialog" max-width="550">

      <v-card class="pa-6">

        <h2 class="mb-5">{{ formTitle }}</h2>

        <v-alert v-if="formError" type="error" class="mb-4">
          {{ formError }}
        </v-alert>

        <v-form @submit.prevent="saveItem">

          <v-text-field
              v-if="formType === 'diet' || formType === 'type'"
              v-model="form.name"
              label="Название"
              variant="outlined"
              required
          />

          <template v-if="formType === 'diet'">

            <v-select
                v-model="form.diet_type"
                :items="types"
                item-title="name"
                item-value="id"
                label="Тип рациона"
                variant="outlined"
                required
            />

            <v-textarea
                v-model="form.contents"
                label="Состав рациона"
                variant="outlined"
                required
            />

          </template>

          <template v-if="formType === 'history'">

            <v-select
                v-model="form.animal"
                :items="animals"
                item-title="name"
                item-value="id"
                label="Животное"
                variant="outlined"
                required
            />

            <v-select
                v-model="form.diet"
                :items="diets"
                item-title="name"
                item-value="id"
                label="Рацион"
                variant="outlined"
                required
            />

            <v-text-field
                v-model="form.start_date"
                label="Дата начала"
                type="date"
                variant="outlined"
                required
            />

            <v-text-field
                v-model="form.end_date"
                label="Дата окончания"
                type="date"
                variant="outlined"
                clearable
            />

          </template>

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
      tab: 'diets',
      diets: [],
      types: [],
      history: [],
      animals: [],

      dialog: false,
      formType: '',
      form: {},

      error: '',
      success: '',
      formError: '',

      endpoints: {
        diet: '/api/diets/',
        type: '/api/diet-types/',
        history: '/api/animal-diets/'
      }
    }
  },

  computed: {
    formTitle() {
      const titles = {
        diet: 'Рацион кормления',
        type: 'Тип рациона',
        history: 'Назначение рациона'
      }

      return titles[this.formType]
    }
  },

  methods: {
    getName(items, id) {
      return items.find(item => item.id === id)?.name || '—'
    },

    getStatus(item) {
      const today = new Date().toLocaleDateString('sv-SE')

      if (item.start_date > today) {
        return 'Запланирован'
      }

      if (item.end_date && item.end_date <= today) {
        return 'Завершён'
      }

      return 'Активный'
    },

    async getList(url) {
      const response = await api.get(url)
      return response.data.results || response.data
    },

    async loadData() {
      this.error = ''

      try {
        const [diets, types, history, animals] =
            await Promise.all([
              this.getList('/api/diets/'),
              this.getList('/api/diet-types/'),
              this.getList('/api/animal-diets/'),
              this.getList('/api/animals/')
            ])

        this.diets = diets
        this.types = types
        this.history = history
        this.animals = animals

      } catch (e) {
        this.error = 'Не удалось загрузить данные'
        console.error(e)
      }
    },

    openForm(type, item = null) {
      this.formType = type
      this.formError = ''

      const defaults = {
        diet: {
          name: '',
          diet_type: null,
          contents: ''
        },
        type: {
          name: ''
        },
        history: {
          animal: null,
          diet: null,
          start_date: '',
          end_date: null
        }
      }

      this.form = item ? { ...item } : defaults[type]
      this.dialog = true
    },

    async saveItem() {
      this.formError = ''
      this.success = ''

      const { id, ...data } = this.form

      if (this.formType === 'history') {
        data.end_date = data.end_date || null

        if (data.end_date && data.end_date <= data.start_date) {
          this.formError = 'Дата окончания должна быть позже даты начала'
          return
        }

        const overlap = this.history.some(item =>
            item.id !== id &&
            item.animal === data.animal &&
            (!item.end_date || item.end_date > data.start_date) &&
            (!data.end_date || item.start_date < data.end_date)
        )

        if (overlap) {
          this.formError = 'На этот период животному уже назначен рацион'
          return
        }
      }

      try {
        const url = this.endpoints[this.formType]

        if (id) {
          await api.patch(`${url}${id}/`, data)
        } else {
          await api.post(url, data)
        }

        this.success = 'Данные успешно сохранены'
        this.dialog = false

        await this.loadData()

      } catch (e) {
        this.formError = e.response?.data
            ? JSON.stringify(e.response.data)
            : 'Ошибка сохранения данных'
      }
    },

    async removeItem(type, item) {
      if (!confirm('Удалить выбранную запись?')) {
        return
      }

      this.error = ''
      this.success = ''

      try {
        await api.delete(`${this.endpoints[type]}${item.id}/`)
        this.success = 'Запись удалена'

        await this.loadData()

      } catch (e) {
        this.error = 'Не удалось удалить запись. Возможно, она используется в других таблицах.'
      }
    }
  },

  mounted() {
    this.loadData()
  }
}
</script>