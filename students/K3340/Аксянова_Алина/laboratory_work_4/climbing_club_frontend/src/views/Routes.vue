<template>
  <div>
    <h1 class="mb-4">Маршруты</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card class="mb-6">
      <v-card-title>Список маршрутов</v-card-title>

      <v-table>
        <thead>
          <tr>
            <th>Название</th>
            <th>Гора</th>
            <th>Описание</th>
            <th>Контрольные точки</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="route in routes" :key="route.id">
            <td>{{ route.name }}</td>
            <td>{{ getMountainName(route.mountain) }}</td>
            <td>{{ route.description }}</td>

            <td>
              <v-btn
                color="primary"
                variant="text"
                @click="selectedRouteId = route.id"
              >
                Точки ({{ route.points.length }})
              </v-btn>
            </td>

            <td>
              <v-btn
                icon="mdi-pencil"
                color="primary"
                variant="text"
                size="small"
                title="Редактировать"
                @click="editRoute(route)"
              />

              <v-btn
                icon="mdi-delete"
                color="error"
                variant="text"
                size="small"
                title="Удалить"
                @click="confirmDelete(route)"
              />
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card class="mb-6">
      <v-card-title>
        {{ editingId ? 'Редактирование маршрута' : 'Добавление маршрута' }}
      </v-card-title>

      <v-card-text>
        <v-form @submit.prevent="saveRoute">
          <v-text-field
            v-model="form.name"
            label="Название маршрута"
            required
          />

          <v-select
            v-model="form.mountain"
            :items="mountains"
            item-title="name"
            item-value="id"
            label="Гора"
            required
          />

          <v-textarea
            v-model="form.description"
            label="Описание маршрута"
            rows="3"
            required
          />

          <v-btn type="submit" color="primary">
            {{ editingId ? 'Сохранить изменения' : 'Добавить' }}
          </v-btn>

          <v-btn
            v-if="editingId"
            variant="outlined"
            class="ml-3"
            @click="clearForm"
          >
            Отмена
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>

    <RoutePoints
      v-if="selectedRoute"
      :key="selectedRoute.id"
      :route="selectedRoute"
      @updated="loadRoutes"
      @close="selectedRouteId = null"
    />

    <v-dialog v-model="dialog" max-width="450">
      <v-card>
        <v-card-title>Удаление маршрута</v-card-title>

        <v-card-text>
          Вы действительно хотите удалить маршрут
          «{{ routeToDelete?.name }}»
          и его контрольные точки?
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialog = false">
            Отмена
          </v-btn>

          <v-btn color="error" @click="deleteRoute">
            Удалить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api from '../api'
import RoutePoints from '../components/RoutePoints.vue'

export default {
  name: 'Routes',

  components: {
    RoutePoints
  },

  data() {
    return {
      routes: [],
      mountains: [],
      selectedRouteId: null,
      editingId: null,
      routeToDelete: null,
      dialog: false,
      error: '',

      form: {
        name: '',
        mountain: null,
        description: ''
      }
    }
  },

  computed: {
    selectedRoute() {
      return this.routes.find(
        route => route.id === this.selectedRouteId
      )
    }
  },

  mounted() {
    this.loadRoutes()
    this.loadMountains()
  },

  methods: {
    async loadRoutes() {
      try {
        const response = await api.get('api/routes/')
        this.routes = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить маршруты'
      }
    },

    async loadMountains() {
      try {
        const response = await api.get('api/mountains/')
        this.mountains = response.data
      } catch (error) {
        this.error = 'Не удалось загрузить список гор'
      }
    },

    getMountainName(id) {
      const mountain = this.mountains.find(item => item.id === id)
      return mountain ? mountain.name : ''
    },

    editRoute(route) {
      this.error = ''
      this.editingId = route.id

      this.form = {
        name: route.name,
        mountain: route.mountain,
        description: route.description
      }
    },

    clearForm() {
      this.editingId = null
      this.error = ''

      this.form = {
        name: '',
        mountain: null,
        description: ''
      }
    },

    async saveRoute() {
      this.error = ''

      if (
        !this.form.name.trim() ||
        !this.form.mountain ||
        !this.form.description.trim()
      ) {
        this.error = 'Заполните все поля'
        return
      }

      try {
        if (this.editingId) {
          await api.put(
            `api/routes/${this.editingId}/`,
            this.form
          )
        } else {
          await api.post('api/routes/', this.form)
        }

        this.clearForm()
        await this.loadRoutes()
      } catch (error) {
        this.error = 'Не удалось сохранить маршрут'
      }
    },

    confirmDelete(route) {
      this.routeToDelete = route
      this.dialog = true
    },

    async deleteRoute() {
      this.error = ''

      try {
        const id = this.routeToDelete.id

        await api.delete(`api/routes/${id}/`)

        if (this.editingId === id) {
          this.clearForm()
        }

        if (this.selectedRouteId === id) {
          this.selectedRouteId = null
        }

        await this.loadRoutes()
      } catch (error) {
        this.error = error.response?.data?.detail ||
          'Не удалось удалить маршрут'
      } finally {
        this.dialog = false
        this.routeToDelete = null
      }
    }
  }
}
</script>