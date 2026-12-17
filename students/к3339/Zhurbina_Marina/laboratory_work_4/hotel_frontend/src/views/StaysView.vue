<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Проживания</h1>
      <v-spacer />
      <v-btn color="primary" @click="openSettle">Поселить клиента</v-btn>
    </div>

    <div class="d-flex mb-4 align-center">
      <v-select
        v-model="filterRoom"
        :items="roomItems"
        item-title="title"
        item-value="value"
        label="Номер"
        clearable
        density="compact"
        hide-details
        max-width="180px"
        class="mr-4"
      />
      <v-text-field
        v-model="filterDateFrom"
        label="Период с"
        type="date"
        density="compact"
        hide-details
        max-width="180px"
        class="mr-4"
      />
      <v-text-field
        v-model="filterDateTo"
        label="по"
        type="date"
        density="compact"
        hide-details
        max-width="180px"
      />
    </div>

    <v-alert v-if="error" type="error" :text="error" class="mb-4" />

    <v-table>
      <thead>
        <tr>
          <th>Клиент</th>
          <th>Номер</th>
          <th>Заезд</th>
          <th>Выезд</th>
          <th>Статус</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="stay in filteredStays" :key="stay.id">
          <td>{{ clientName(stay.client) }}</td>
          <td>{{ roomNumber(stay.room) }}</td>
          <td>{{ formatDate(stay.settlement_date) }}</td>
          <td>{{ formatDate(stay.departure_date) }}</td>
          <td>
            <v-chip :color="stay.departure_date ? 'grey' : 'green'" size="small">
              {{ stay.departure_date ? 'Завершено' : 'Активно' }}
            </v-chip>
          </td>
          <td>
            <v-btn
              v-if="!stay.departure_date"
              color="warning"
              size="small"
              variant="tonal"
              @click="openEvict(stay)"
            >
              Выселить
            </v-btn>
          </td>
        </tr>
        <tr v-if="!filteredStays.length">
          <td colspan="6">Проживаний нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="settleDialog" max-width="520">
      <v-card title="Поселение клиента">
        <v-card-text>
          <v-select
            v-model="settleForm.client"
            :items="clientItems"
            item-title="title"
            item-value="value"
            label="Клиент"
          />
          <v-select
            v-model="settleForm.room"
            :items="freeRoomItems"
            item-title="title"
            item-value="value"
            label="Свободный номер"
          />
          <v-text-field v-model="settleForm.settlement_date" label="Дата заезда" type="date" />
          <v-alert v-if="settleError" type="error" :text="settleError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="settleDialog = false">Отмена</v-btn>
          <v-btn color="primary" :disabled="saving" @click="settle">Поселить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="evictDialog" max-width="420">
      <v-card title="Выселение">
        <v-card-text>
          <p v-if="evictTarget">
            {{ clientName(evictTarget.client) }}, номер
            {{ roomNumber(evictTarget.room) }}
          </p>
          <v-text-field v-model="evictDate" label="Дата выезда" type="date" />
          <v-alert v-if="evictError" type="error" :text="evictError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="evictDialog = false">Отмена</v-btn>
          <v-btn color="warning" :disabled="saving" @click="evict">Выселить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-row class="mt-4">
      <v-col cols="12" md="6">
        <v-card title="Клиенты номера за период">
          <v-card-text>
            <v-select
              v-model="rgForm.room"
              :items="roomItems"
              item-title="title"
              item-value="value"
              label="Номер"
              density="compact"
            />
            <div class="d-flex">
              <v-text-field v-model="rgForm.dateFrom" label="С" type="date" density="compact" class="mr-2" />
              <v-text-field v-model="rgForm.dateTo" label="По" type="date" density="compact" />
            </div>
            <v-btn
              color="primary"
              variant="tonal"
              class="mt-2"
              :disabled="rgLoading"
              @click="runRoomGuests"
            >
              Запросить
            </v-btn>
            <v-alert v-if="rgError" type="error" :text="rgError" class="mt-2" />
            <template v-if="rgResult">
              <p class="mt-2">
                Номер {{ rgResult.room.room_number }} (этаж
                {{ rgResult.room.floor }}), проживавших: {{ rgResult.guests_count }}
              </p>
              <v-table density="compact">
                <thead>
                  <tr>
                    <th>Клиент</th>
                    <th>Паспорт</th>
                    <th>Заезд</th>
                    <th>Выезд</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(guest, i) in rgResult.guests" :key="i">
                    <td>{{ fullName(guest.client) }}</td>
                    <td>{{ guest.client.passport_number }}</td>
                    <td>{{ formatDate(guest.settlement_date) }}</td>
                    <td>{{ formatDate(guest.departure_date) }}</td>
                  </tr>
                </tbody>
              </v-table>
            </template>
          </v-card-text>
        </v-card>
      </v-col>

      <v-col cols="12" md="6">
        <v-card title="Клиенты, жившие в те же дни">
          <v-card-text>
            <v-select
              v-model="cgForm.client"
              :items="clientItems"
              item-title="title"
              item-value="value"
              label="Клиент"
              density="compact"
            />
            <div class="d-flex">
              <v-text-field v-model="cgForm.dateFrom" label="С" type="date" density="compact" class="mr-2" />
              <v-text-field v-model="cgForm.dateTo" label="По" type="date" density="compact" />
            </div>
            <v-btn
              color="primary"
              variant="tonal"
              class="mt-2"
              :disabled="cgLoading"
              @click="runCoGuests"
            >
              Запросить
            </v-btn>
            <v-alert v-if="cgError" type="error" :text="cgError" class="mt-2" />
            <template v-if="cgResult">
              <p class="mt-2">Совпадений: {{ cgResult.co_guests.length }}</p>
              <div v-for="group in cgResult.co_guests" :key="group.client.id" class="mb-2">
                <strong>{{ fullName(group.client) }}</strong> — {{ group.city }}
                <div v-for="(st, i) in group.stays" :key="i" class="ml-4">
                  номер {{ st.room_number }}: {{ formatDate(st.settlement_date) }} —
                  {{ formatDate(st.departure_date) }}
                </div>
              </div>
            </template>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { errorText } from '@/api/errors'

export default {
  name: 'StaysView',
  data() {
    return {
      stays: [],
      clients: [],
      rooms: [],
      freeRooms: [],
      filterRoom: null,
      filterDateFrom: '',
      filterDateTo: '',
      settleDialog: false,
      settleForm: { client: null, room: null, settlement_date: '' },
      settleError: '',
      evictDialog: false,
      evictTarget: null,
      evictDate: '',
      evictError: '',
      rgForm: { room: null, dateFrom: '', dateTo: '' },
      rgResult: null,
      rgError: '',
      rgLoading: false,
      cgForm: { client: null, dateFrom: '', dateTo: '' },
      cgResult: null,
      cgError: '',
      cgLoading: false,
      error: '',
      saving: false
    }
  },
  computed: {
    roomItems() {
      return this.rooms.map((r) => ({
        title: `${r.room_number} (${r.floor} этаж)`,
        value: r.id
      }))
    },
    clientItems() {
      return this.clients.map((c) => ({ title: this.fullName(c), value: c.id }))
    },
    freeRoomItems() {
      return this.freeRooms.map((r) => ({
        title: `${r.room_number} — ${r.capacity}-местный, ${r.floor} этаж`,
        value: r.id
      }))
    },
    filteredStays() {
      return [...this.stays]
        .filter((s) => {
          if (this.filterRoom !== null && s.room !== this.filterRoom) return false
          if (this.filterDateTo && s.settlement_date > this.filterDateTo) return false
          if (
            this.filterDateFrom &&
            s.departure_date &&
            s.departure_date < this.filterDateFrom
          ) {
            return false
          }
          return true
        })
        .sort((a, b) => (a.settlement_date < b.settlement_date ? 1 : -1))
    }
  },
  methods: {
    fullName(client) {
      if (!client) return ''
      return [client.last_name, client.first_name, client.middle_name]
        .filter(Boolean)
        .join(' ')
    },
    clientName(id) {
      return this.fullName(this.clients.find((c) => c.id === id))
    },
    roomNumber(id) {
      const room = this.rooms.find((r) => r.id === id)
      return room ? room.room_number : id
    },
    formatDate(value) {
      return value ? value.split('-').reverse().join('.') : '—'
    },
    todayIso() {
      const d = new Date()
      const mm = String(d.getMonth() + 1).padStart(2, '0')
      const dd = String(d.getDate()).padStart(2, '0')
      return `${d.getFullYear()}-${mm}-${dd}`
    },
    async fetchData() {
      try {
        const [staysRes, clientsRes, roomsRes] = await Promise.all([
          http.get('/api/stays/'),
          http.get('/api/clients/'),
          http.get('/api/rooms/')
        ])
        this.stays = staysRes.data
        this.clients = clientsRes.data
        this.rooms = roomsRes.data
      } catch (e) {
        this.error = errorText(e)
      }
    },
    async fetchFreeRooms() {
      try {
        const response = await http.get('/api/queries/free-rooms/')
        this.freeRooms = response.data.free_rooms
      } catch (e) {
        this.error = errorText(e)
      }
    },
    openSettle() {
      this.settleForm = { client: null, room: null, settlement_date: this.todayIso() }
      this.settleError = ''
      this.settleDialog = true
      this.fetchFreeRooms()
    },
    async settle() {
      if (this.saving) return
      this.saving = true
      this.settleError = ''
      try {
        await http.post('/api/stays/', {
          client: this.settleForm.client,
          room: this.settleForm.room,
          settlement_date: this.settleForm.settlement_date
        })
        this.settleDialog = false
        await this.fetchData()
      } catch (e) {
        this.settleError = errorText(e)
      } finally {
        this.saving = false
      }
    },
    openEvict(stay) {
      this.evictTarget = stay
      this.evictDate = this.todayIso()
      this.evictError = ''
      this.evictDialog = true
    },
    async evict() {
      if (this.saving || !this.evictTarget) return
      this.saving = true
      this.evictError = ''
      try {
        await http.patch(`/api/stays/${this.evictTarget.id}/`, {
          departure_date: this.evictDate
        })
        this.evictDialog = false
        await this.fetchData()
      } catch (e) {
        this.evictError = errorText(e)
      } finally {
        this.saving = false
      }
    },
    async runRoomGuests() {
      if (this.rgLoading) return
      this.rgLoading = true
      this.rgResult = null
      this.rgError = ''
      try {
        const response = await http.get('/api/queries/room-guests/', {
          params: {
            room_id: this.rgForm.room,
            date_from: this.rgForm.dateFrom,
            date_to: this.rgForm.dateTo
          }
        })
        this.rgResult = response.data
      } catch (e) {
        this.rgError = errorText(e)
      } finally {
        this.rgLoading = false
      }
    },
    async runCoGuests() {
      if (this.cgLoading) return
      this.cgLoading = true
      this.cgResult = null
      this.cgError = ''
      try {
        const response = await http.get('/api/queries/co-guests/', {
          params: {
            client_id: this.cgForm.client,
            date_from: this.cgForm.dateFrom,
            date_to: this.cgForm.dateTo
          }
        })
        this.cgResult = response.data
      } catch (e) {
        this.cgError = errorText(e)
      } finally {
        this.cgLoading = false
      }
    }
  },
  mounted() {
    this.fetchData()
  }
}
</script>
