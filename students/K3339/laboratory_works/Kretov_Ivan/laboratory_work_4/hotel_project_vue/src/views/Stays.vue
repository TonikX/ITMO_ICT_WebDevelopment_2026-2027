<template>
  <h1>Заселение</h1>
  <v-alert v-if="error" type="error">{{ error }}</v-alert>
  <v-alert v-if="message" type="success">{{ message }}</v-alert>
  <v-card class="pa-5 mb-6">
    <form @submit.prevent="saveStay()">
      <v-row>
        <v-col cols="12" sm="6">
          <v-select v-model="stay.room_id" label="Номер" :items="rooms" item-value="id"
                    item-title="room_number" no-data-text="Нет номеров" />
        </v-col>
        <v-col cols="12" sm="6">
          <v-select v-model="stay.guest_id" label="Гость" :items="guests" item-value="id"
                    :item-title="guestName" no-data-text="Сначала добавьте гостя" />
        </v-col>
        <v-col cols="12" sm="6">
          <v-text-field v-model="stay.check_in_date" type="date" label="Заезд" :min="today" required />
        </v-col>
        <v-col cols="12" sm="6">
          <v-text-field v-model="stay.check_out_date" type="date" label="Выезд"
                        :min="stay.check_in_date" required />
        </v-col>
      </v-row>
      <p class="mb-4" v-if="stay.check_out_date && !validDates">Выберите выезд позже заезда.</p>
      <p class="mb-4" v-else-if="stay.room_id && validDates">
        {{ busy ? 'Номер занят в выбранные даты' : 'Номер свободен в выбранные даты' }}
      </p>
      <v-btn type="submit" color="primary" :disabled="!canSave || saving">Заселить</v-btn>
      <v-btn variant="text" to="/guests">Добавить гостя</v-btn>
    </form>
  </v-card>
  <v-tabs v-model="filter" color="primary" class="mb-4">
    <v-tab value="current">Проживают сейчас</v-tab>
    <v-tab value="all">Все заселения</v-tab>
  </v-tabs>
  <p v-if="!visibleStays.length">
    {{ filter === 'current' ? 'Сейчас никто не проживает' : 'Заселений пока нет' }}
  </p>
  <v-card v-else>
    <v-table>
      <thead><tr><th>Номер</th><th>Гость</th><th>Заезд</th><th>Выезд</th><th></th></tr></thead>
      <tbody>
        <tr v-for="item in visibleStays" :key="item.id">
          <td>{{ item.number }}</td><td>{{ item.name }}</td>
          <td>{{ item.check_in_date }}</td><td>{{ item.check_out_date }}</td>
          <td>
            <v-btn v-if="item.active" variant="outlined" :disabled="saving" @click="checkout(item)">
              Выселить
            </v-btn>
            <span v-else>{{ item.check_in_date > today ? 'Ожидается заезд' : 'Выселен' }}</span>
          </td>
        </tr>
      </tbody>
    </v-table>
  </v-card>
</template>

<script>
import api, { guestName, occupied, errorText } from '@/api'

export default {
  data() {
    return {
      rooms: [], guests: [], stays: [], today: '', error: '', message: '', saving: false,
      filter: 'current',
      stay: {
        room_id: Number(this.$route.query.room) || null, guest_id: null,
        check_in_date: '', check_out_date: ''
      }
    }
  },
  computed: {
    validDates() {
      return this.stay.check_in_date >= this.today && this.stay.check_out_date > this.stay.check_in_date
    },
    busy() {
      return occupied(this.stays, this.stay.room_id, this.stay.check_in_date, this.stay.check_out_date)
    },
    canSave() {
      return this.today && this.stay.room_id && this.stay.guest_id && this.validDates && !this.busy
    },
    visibleStays() {
      const rows = this.stays.map(item => ({
        ...item,
        active: item.check_in_date <= this.today && this.today < item.check_out_date,
        number: this.rooms.find(room => room.id === item.room_id)?.room_number,
        name: guestName(this.guests.find(guest => guest.id === item.guest_id))
      }))
      return this.filter === 'current' ? rows.filter(item => item.active) : rows
    }
  },
  methods: {
    guestName,
    checkout(item) {
      if (confirm('Выселить гостя из номера ' + item.number + ' сегодня?')) {
        this.saveStay(item.id)
      }
    },
    async saveStay(id) {
      if (this.saving || (!id && !this.canSave)) return
      this.saving = true
      this.error = ''
      this.message = ''
      try {
        if (id) {
          const response = await api.patch('stays/' + id + '/', { check_out_date: this.today })
          this.stays = this.stays.map(item => item.id === id ? response.data : item)
          this.message = 'Выезд оформлен'
        } else {
          const response = await api.post('stays/create/', this.stay)
          this.stays.push(response.data)
          this.stay.guest_id = null
          this.stay.check_out_date = ''
          this.message = 'Заселение оформлено'
        }
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.saving = false
      }
    }
  },
  async mounted() {
    try {
      const [rooms, guests, stays, info] = await Promise.all([
        api.get('rooms/'), api.get('guests/'), api.get('stays/'), api.get('rooms/free/')
      ])
      this.rooms = rooms.data
      if (!this.rooms.some(room => room.id === this.stay.room_id)) this.stay.room_id = null
      this.guests = guests.data
      this.stays = stays.data
      this.today = info.data.date
      this.stay.check_in_date = this.today
    } catch (e) {
      this.error = errorText(e)
    }
  }
}
</script>
