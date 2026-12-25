<template>
  <div>
    <v-card class="mb-6">
      <v-card-title class="d-flex align-center">
        Контрольные точки маршрута «{{ route.name }}»

        <v-spacer />

        <v-btn
          icon="mdi-close"
          variant="text"
          @click="$emit('close')"
        />
      </v-card-title>

      <v-table>
        <thead>
          <tr>
            <th>Номер</th>
            <th>Название</th>
            <th>Широта</th>
            <th>Долгота</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="point in route.points" :key="point.id">
            <td>{{ point.position }}</td>
            <td>{{ point.name }}</td>
            <td>{{ point.latitude }}</td>
            <td>{{ point.longitude }}</td>

            <td>
              <v-btn
                icon="mdi-pencil"
                color="primary"
                variant="text"
                size="small"
                title="Редактировать"
                @click="editPoint(point)"
              />

              <v-btn
                icon="mdi-delete"
                color="error"
                variant="text"
                size="small"
                title="Удалить"
                @click="confirmDelete(point)"
              />
            </td>
          </tr>

          <tr v-if="route.points.length === 0">
            <td colspan="5" class="text-center">
              Контрольные точки отсутствуют
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-card class="mb-6">
      <v-card-title>
        {{ editingId
          ? 'Редактирование контрольной точки'
          : 'Добавление контрольной точки' }}
      </v-card-title>

      <v-card-text>
        <v-alert v-if="error" type="error" class="mb-4">
          {{ error }}
        </v-alert>

        <v-form @submit.prevent="savePoint">
          <v-text-field
            v-model.number="form.position"
            label="Порядковый номер"
            type="number"
            min="1"
            required
          />

          <v-text-field
            v-model="form.name"
            label="Название точки"
            required
          />

          <v-row>
            <v-col cols="12" md="6">
              <v-text-field
                v-model="form.latitude"
                label="Широта"
                type="number"
                step="0.00001"
                min="-90"
                max="90"
                required
              />
            </v-col>

            <v-col cols="12" md="6">
              <v-text-field
                v-model="form.longitude"
                label="Долгота"
                type="number"
                step="0.00001"
                min="-180"
                max="180"
                required
              />
            </v-col>
          </v-row>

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

    <v-dialog v-model="dialog" max-width="450">
      <v-card>
        <v-card-title>Удаление точки</v-card-title>

        <v-card-text>
          Вы действительно хотите удалить точку
          «{{ pointToDelete?.name }}»?
        </v-card-text>

        <v-card-actions>
          <v-spacer />

          <v-btn @click="dialog = false">
            Отмена
          </v-btn>

          <v-btn color="error" @click="deletePoint">
            Удалить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import api from '../api'

export default {
  name: 'RoutePoints',

  props: {
    route: Object
  },

  emits: ['updated', 'close'],

  data() {
    return {
      editingId: null,
      pointToDelete: null,
      dialog: false,
      error: '',

      form: {
        position: null,
        name: '',
        latitude: '',
        longitude: ''
      }
    }
  },

  methods: {
    clearForm() {
      this.editingId = null
      this.error = ''

      this.form = {
        position: null,
        name: '',
        latitude: '',
        longitude: ''
      }
    },

    editPoint(point) {
      this.error = ''
      this.editingId = point.id

      this.form = {
        position: point.position,
        name: point.name,
        latitude: point.latitude,
        longitude: point.longitude
      }
    },

    async savePoint() {
      this.error = ''

      const position = Number(this.form.position)
      const latitude = Number(this.form.latitude)
      const longitude = Number(this.form.longitude)

      if (
        !this.form.name.trim() ||
        !Number.isInteger(position) ||
        position < 1 ||
        this.form.latitude === '' ||
        this.form.longitude === '' ||
        this.form.latitude == null ||
        this.form.longitude == null
      ) {
        this.error = 'Заполните все поля корректно'
        return
      }

      if (
        !Number.isFinite(latitude) ||
        !Number.isFinite(longitude) ||
        latitude < -90 ||
        latitude > 90 ||
        longitude < -180 ||
        longitude > 180
      ) {
        this.error = 'Неверные координаты'
        return
      }

      const exists = this.route.points.some(
        point => point.position === position &&
          point.id !== this.editingId
      )

      if (exists) {
        this.error = 'Точка с таким номером уже существует'
        return
      }

      const data = {
        route: this.route.id,
        position: position,
        name: this.form.name,
        latitude: latitude,
        longitude: longitude
      }

      try {
        if (this.editingId) {
          await api.put(
            `api/route-points/${this.editingId}/`,
            data
          )
        } else {
          await api.post('api/route-points/', data)
        }

        this.clearForm()
        this.$emit('updated')
      } catch (error) {
        this.error = 'Не удалось сохранить контрольную точку'
      }
    },

    confirmDelete(point) {
      this.pointToDelete = point
      this.dialog = true
    },

    async deletePoint() {
      this.error = ''

      try {
        const id = this.pointToDelete.id

        await api.delete(`api/route-points/${id}/`)

        if (this.editingId === id) {
          this.clearForm()
        }

        this.$emit('updated')
      } catch (error) {
        this.error = 'Не удалось удалить контрольную точку'
      } finally {
        this.dialog = false
        this.pointToDelete = null
      }
    }
  }
}
</script>