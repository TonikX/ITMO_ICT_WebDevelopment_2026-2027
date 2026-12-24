<template>
  <h1>Номера</h1>
  <v-alert v-if="error" type="error">{{ error }}</v-alert>
  <v-progress-linear v-else-if="loading" indeterminate />
  <p v-else-if="!rooms.length">В гостинице пока нет номеров.</p>
  <v-row v-else>
    <v-col v-for="room in rooms" :key="room.id" cols="12" sm="6" md="4">
      <v-card class="pa-5" :to="'/rooms/' + room.id">
        <h2>№ {{ room.room_number }}</h2>
        <p>{{ room.type.type_name }}, этаж {{ room.floor.floor_number }}</p>
        <v-divider class="my-4" />
        <div class="d-flex justify-space-between">
          <strong>{{ room.type.price_per_day }} ₽ / сутки</strong>
          <span class="text-primary">Подробнее →</span>
        </div>
      </v-card>
    </v-col>
  </v-row>
</template>

<script>
import api, { errorText } from '@/api'

export default {
  data() {
    return { rooms: [], loading: true, error: '' }
  },
  async mounted() {
    try {
      const [rooms, types, floors] = await Promise.all([
        api.get('rooms/'), api.get('room_types/'), api.get('floors/')
      ])
      this.rooms = rooms.data.map(room => ({
        ...room,
        type: types.data.find(type => type.id === room.type_id),
        floor: floors.data.find(floor => floor.id === room.floor_id)
      }))
    } catch (e) {
      this.error = errorText(e)
    } finally {
      this.loading = false
    }
  }
}
</script>
