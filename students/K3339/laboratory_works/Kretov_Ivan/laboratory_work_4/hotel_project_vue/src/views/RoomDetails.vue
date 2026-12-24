<template>
  <v-btn to="/rooms" variant="text" class="mb-4">← Все номера</v-btn>
  <v-alert v-if="error" type="error">{{ error }}</v-alert>
  <v-card v-else-if="room" class="pa-6">
    <h1>Номер {{ room.room_number }}</h1>
    <v-chip :color="busy ? 'warning' : 'primary'">{{ busy ? 'Занят' : 'Свободен' }} сегодня</v-chip>
    <v-table class="my-4">
      <tbody>
        <tr><td>Этаж</td><td>{{ room.floor_id.floor_number }}</td></tr>
        <tr><td>Тип</td><td>{{ room.type_id.type_name }}</td></tr>
        <tr><td>Количество мест</td><td>{{ room.type_id.capacity }}</td></tr>
        <tr><td>Стоимость за сутки</td><td>{{ room.type_id.price_per_day }} ₽</td></tr>
        <tr><td>Телефон</td><td>{{ room.phone }}</td></tr>
      </tbody>
    </v-table>
    <v-btn color="primary" :to="'/stays?room=' + room.id">Выбрать даты</v-btn>
  </v-card>
</template>

<script>
import api, { errorText } from '@/api'

export default {
  data() {
    return { room: null, busy: false, error: '' }
  },
  async mounted() {
    try {
      const [room, stays, info] = await Promise.all([
        api.get('rooms/' + this.$route.params.id + '/full/'),
        api.get('stays/'), api.get('rooms/free/')
      ])
      this.room = room.data
      const today = info.data.date
      this.busy = stays.data.some(stay => stay.room_id === this.room.id &&
        stay.check_in_date <= today && today < stay.check_out_date)
    } catch (e) {
      this.error = errorText(e)
    }
  }
}
</script>
