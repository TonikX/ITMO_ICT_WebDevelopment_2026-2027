<template>
  <v-container>
    <v-btn to="/rooms" variant="text" class="mb-4">
      Назад к списку номеров
    </v-btn>

    <v-alert v-if="error" type="error">
      {{ error }}
    </v-alert>

    <v-progress-linear
      v-if="loading"
      indeterminate
      color="primary"
    />

    <template v-else-if="room">
      <h1 class="mb-5">Номер {{ room.number }}</h1>

      <v-card max-width="750" class="pa-4">
        <v-table>
          <tbody>
            <tr>
              <th>Этаж</th>
              <td>{{ room.floorNumber }}</td>
            </tr>

            <tr>
              <th>Тип номера</th>
              <td>{{ room.typeName }}</td>
            </tr>

            <tr>
              <th>Вместимость</th>
              <td>{{ room.capacity }}</td>
            </tr>

            <tr>
              <th>Количество проживающих</th>
              <td>{{ room.occupied }}</td>
            </tr>

            <tr>
              <th>Свободные места</th>
              <td>{{ room.freePlaces }}</td>
            </tr>

            <tr>
              <th>Стоимость за сутки</th>
              <td>{{ room.price }}</td>
            </tr>

            <tr>
              <th>Телефон</th>
              <td>{{ room.phone }}</td>
            </tr>

            <tr>
              <th>Статус</th>
              <td>
                <v-chip
                  :color="room.freePlaces > 0 ? 'success' : 'error'"
                >
                  {{ room.freePlaces > 0 ? 'Есть места' : 'Занят' }}
                </v-chip>
              </td>
            </tr>
          </tbody>
        </v-table>
      </v-card>
    </template>
  </v-container>
</template>

<script>
import { getRooms } from '../services/hotel'

export default {
  data() {
    return {
      room: null,
      loading: false,
      error: '',
    }
  },

  mounted() {
    this.loadRoom()
  },

  methods: {
    async loadRoom() {
      this.loading = true

      try {
        const rooms = await getRooms()

        this.room = rooms.find(
          room => String(room.id) === this.$route.params.id
        )

        if (!this.room) {
          this.error = 'Номер не найден'
        }
      } catch {
        this.error = 'Не удалось загрузить информацию о номере'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>