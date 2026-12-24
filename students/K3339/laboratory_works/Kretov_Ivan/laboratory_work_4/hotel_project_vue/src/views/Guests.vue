<template>
  <div class="d-flex justify-space-between align-center mb-4">
    <h1 class="mb-0">Гости</h1>
    <v-btn color="primary" :disabled="loading" @click="showForm = true">Добавить гостя</v-btn>
  </div>
  <v-dialog v-model="showForm" max-width="460">
    <v-card class="pa-6">
      <guest-form @created="reset" @cancel="showForm = false" />
    </v-card>
  </v-dialog>
  <v-card class="pa-5">
    <form @submit.prevent="search">
      <v-row>
        <v-col cols="12" sm="4">
          <v-select v-model="room" :items="rooms" item-value="id" item-title="room_number" label="Номер" />
        </v-col>
        <v-col cols="12" sm="4">
          <v-text-field v-model="start" type="date" label="С" required />
        </v-col>
        <v-col cols="12" sm="4">
          <v-text-field v-model="end" type="date" label="По" :min="start" required />
        </v-col>
      </v-row>
      <v-btn type="submit" color="primary" :disabled="!room || loading">Найти</v-btn>
      <v-btn variant="text" @click="reset" :disabled="loading">Все гости</v-btn>
    </form>
    <v-alert v-if="error" class="mt-4" type="error">{{ error }}</v-alert>
    <v-progress-linear v-if="loading" class="mt-4" indeterminate />
    <p v-else-if="!guests.length" class="mt-4">Гости не найдены</p>
    <v-table v-else class="mt-4">
      <thead>
        <tr>
          <th>ФИО</th><th>Город</th>
          <th v-if="showDates">Период проживания</th>
          <th class="text-right">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="guest in guests" :key="guest.id">
          <td>{{ guestName(guest) }}</td><td>{{ guest.city }}</td>
          <td v-if="showDates">
            <div v-for="stay in guest.stays" :key="stay.id" class="text-no-wrap">
              С {{ stay.check_in_date }} по {{ stay.check_out_date }}
            </div>
          </td>
          <td class="text-right">
            <v-btn color="error" variant="text" @click="deleteGuest(guest)">Удалить гостя</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
  </v-card>
</template>

<script>
import GuestForm from '@/components/GuestForm.vue'
import api, { errorText, guestName } from '@/api'

export default {
  components: { GuestForm },
  data() {
    return {
      guests: [], rooms: [], room: null, start: '', end: '',
      showForm: false, showDates: false, error: '', loading: false
    }
  },
  methods: {
    guestName,
    async deleteGuest(guest) {
      if (this.loading) return
      const message = 'Удалить гостя "' + guestName(guest) + '"? Все его проживания и начисления тоже будут удалены.'
      if (!confirm(message)) return
      this.loading = true
      this.error = ''
      try {
        await api.delete('guests/' + guest.id + '/')
        this.guests = this.guests.filter(item => item.id !== guest.id)
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.loading = false
      }
    },
    reset() {
      this.showForm = false
      this.room = null
      this.start = ''
      this.end = ''
      this.search()
    },
    async search() {
      this.error = ''
      this.loading = true
      try {
        const byRoom = !!this.room
        const response = byRoom
          ? await api.get('rooms/' + this.room + '/guests/', {
              params: { date_from: this.start, date_to: this.end }
            })
          : await api.get('guests/')
        this.guests = response.data
        this.showDates = byRoom
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.loading = false
      }
    }
  },
  async mounted() {
    await this.search()
    try {
      this.rooms = (await api.get('rooms/')).data
    } catch (e) {
      this.error = errorText(e)
    }
  }
}
</script>
