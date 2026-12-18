<template>
  <v-container>
    <h1 class="mb-5">Заселение и выселение</h1>

    <v-alert v-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-alert v-if="message" type="success" class="mb-4">
      {{ message }}
    </v-alert>

    <v-card max-width="750" class="pa-5 mb-5">
      <v-card-title>Заселение клиента</v-card-title>

      <v-card-text>
        <v-form @submit.prevent="checkIn">
          <v-select
            v-model="form.client"
            :items="clientOptions"
            item-title="title"
            item-value="id"
            label="Клиент"
            variant="outlined"
          />

          <v-text-field
            v-model="form.check_in"
            label="Дата заселения"
            type="date"
            variant="outlined"
          />

          <v-text-field
            v-model="form.check_out"
            label="Дата выселения (необязательно)"
            type="date"
            variant="outlined"
          />

          <v-btn
            type="button"
            color="primary"
            variant="outlined"
            :disabled="busy"
            class="mb-4"
            @click="checkAvailability"
          >
            Проверить свободные номера
          </v-btn>

          <v-alert
            v-if="freeReport"
            type="info"
            class="mb-4"
          >
            Свободных номеров на {{ freeReport.date }}:
            {{ freeReport.free_count }}.

            <div v-if="freeReport.free_rooms.length">
              Номера:
              {{ freeReport.free_rooms.map(room => room.number).join(', ') }}
            </div>
          </v-alert>

          <v-select
            v-model="form.room"
            :items="rooms"
            item-title="number"
            item-value="id"
            label="Номер"
            variant="outlined"
          />

          <v-btn
            type="submit"
            color="primary"
            :disabled="busy"
          >
            Заселить
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>

    <v-card max-width="750" class="pa-5">
      <v-card-title>Выселение клиента</v-card-title>

      <v-card-text>
        <v-form @submit.prevent="checkOut">
          <v-select
            v-model="selectedStay"
            :items="openStays"
            item-title="title"
            item-value="id"
            label="Клиент и номер"
            variant="outlined"
          />

          <v-text-field
            v-model="checkoutDate"
            label="Дата выселения"
            type="date"
            variant="outlined"
          />

          <v-btn
            type="submit"
            color="primary"
            :disabled="busy"
          >
            Выселить
          </v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-container>
</template>

<script>
import api from '../services/api'

export default {
  data() {
    return {
      clients: [],
      rooms: [],
      stays: [],
      freeReport: null,

      form: {
        client: null,
        room: null,
        check_in: '',
        check_out: '',
      },

      selectedStay: null,
      checkoutDate: '',
      busy: false,
      error: '',
      message: '',
    }
  },

  computed: {
    clientOptions() {
      return this.clients.map(client => ({
        id: client.id,
        title: `${client.last_name} ${client.first_name}`,
      }))
    },

    openStays() {
      return this.stays
        .filter(stay => stay.check_out === null)
        .map(stay => {
          const client = this.clients.find(
            item => item.id === stay.client
          )

          const room = this.rooms.find(
            item => item.id === stay.room
          )

          return {
            id: stay.id,
            title: `${client.last_name} ${client.first_name} — № ${room.number}`,
          }
        })
    },
  },

  watch: {
    'form.check_in'() {
      this.freeReport = null
    },
  },

  mounted() {
    this.loadData()
  },

  methods: {
    async loadData() {
      try {
        const [clients, rooms, stays] = await Promise.all([
          api.get('/api/clients/'),
          api.get('/api/rooms/'),
          api.get('/api/stays/'),
        ])

        this.clients = clients.data
        this.rooms = rooms.data
        this.stays = stays.data
      } catch {
        this.error = 'Не удалось загрузить данные'
      }
    },

    showError(error) {
      const data = error.response?.data

      this.error = data && typeof data === 'object'
        ? Object.values(data).flat().join(' ')
        : 'Не удалось выполнить операцию'
    },

    async checkAvailability() {
      this.error = ''
      this.freeReport = null

      if (!this.form.check_in) {
        this.error = 'Укажите дату заселения'
        return
      }

      this.busy = true

      try {
        const response = await api.get('/api/reports/free-rooms/', {
          params: {
            date: this.form.check_in,
          },
        })

        this.freeReport = response.data
      } catch (error) {
        this.showError(error)
      } finally {
        this.busy = false
      }
    },

    async checkIn() {
      this.error = ''
      this.message = ''

      if (!this.form.client || !this.form.room || !this.form.check_in) {
        this.error = 'Выберите клиента, номер и дату заселения'
        return
      }

      if (
        this.form.check_out &&
        this.form.check_out <= this.form.check_in
      ) {
        this.error = 'Дата выселения должна быть позже даты заселения'
        return
      }

      this.busy = true

      try {
        await api.post('/api/stays/', {
          client: this.form.client,
          room: this.form.room,
          check_in: this.form.check_in,
          check_out: this.form.check_out || null,
        })

        this.message = 'Заселение успешно оформлено'

        this.form = {
          client: null,
          room: null,
          check_in: '',
          check_out: '',
        }

        this.freeReport = null

        await this.loadData()
      } catch (error) {
        this.showError(error)
      } finally {
        this.busy = false
      }
    },

    async checkOut() {
      this.error = ''
      this.message = ''

      if (!this.selectedStay || !this.checkoutDate) {
        this.error = 'Выберите проживание и дату выселения'
        return
      }

      this.busy = true

      try {
        await api.patch(`/api/stays/${this.selectedStay}/`, {
          check_out: this.checkoutDate,
        })

        this.message = 'Выселение успешно оформлено'

        this.selectedStay = null
        this.checkoutDate = ''
        this.freeReport = null

        await this.loadData()
      } catch (error) {
        this.showError(error)
      } finally {
        this.busy = false
      }
    },
  },
}
</script>