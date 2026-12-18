<template>
  <v-container>
    <h1 class="mb-5">Номера</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-progress-linear
      v-if="loading"
      indeterminate
      color="primary"
    />

    <v-card v-else-if="!error">
      <v-table>
        <thead>
          <tr>
            <th>Номер</th>
            <th>Этаж</th>
            <th>Тип номера</th>
            <th>Вместимость</th>
            <th>Свободные места</th>
            <th>Цена за сутки</th>
            <th>Статус</th>
            <th>Действия</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="room in rooms" :key="room.id">
            <td>{{ room.number }}</td>
            <td>{{ room.floorNumber }}</td>
            <td>{{ room.typeName }}</td>
            <td>{{ room.capacity }}</td>
            <td>{{ room.freePlaces }}</td>
            <td>{{ room.price }}</td>

            <td>
              <v-chip
                :color="room.freePlaces > 0 ? 'success' : 'error'"
              >
                {{ room.freePlaces > 0 ? 'Есть места' : 'Занят' }}
              </v-chip>
            </td>
            
              <td>
                <v-btn
                    :to="`/rooms/${room.id}`"
                    color="primary"
                    variant="text"
                  >
                    Подробнее
                </v-btn>
            </td>
          </tr>

          <tr v-if="rooms.length === 0">
            <td colspan="8">Номера отсутствуют</td>
          </tr>
        </tbody>
      </v-table>
    </v-card>
  </v-container>
</template>

<script>
import { getRooms } from '../services/hotel'

export default {
  data() {
    return {
      rooms: [],
      loading: false,
      error: '',
    }
  },

  mounted() {
    this.loadRooms()
  },

  methods: {
    async loadRooms() {
      this.loading = true

      try {
        this.rooms = await getRooms()
      } catch {
        this.error = 'Не удалось загрузить список номеров'
      } finally {
        this.loading = false
      }
    },
  },
}
</script>