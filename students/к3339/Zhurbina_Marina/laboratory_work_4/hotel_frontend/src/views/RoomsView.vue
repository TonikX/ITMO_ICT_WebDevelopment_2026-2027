<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Номера</h1>
      <v-spacer />
      <v-btn color="primary" @click="openCreate">Добавить номер</v-btn>
    </div>

    <div class="d-flex mb-4">
      <v-select
        v-model="filterFloor"
        :items="floors"
        label="Этаж"
        clearable
        density="compact"
        hide-details
        max-width="160px"
        class="mr-4"
      />
      <v-select
        v-model="filterCapacity"
        :items="capacityItems"
        item-title="title"
        item-value="value"
        label="Тип номера"
        clearable
        density="compact"
        hide-details
        max-width="200px"
      />
    </div>

    <v-alert v-if="error" type="error" :text="error" class="mb-4" />

    <v-table>
      <thead>
        <tr>
          <th>Номер</th>
          <th>Тип</th>
          <th>Этаж</th>
          <th>Телефон</th>
          <th>Цена за сутки</th>
          <th>Статус</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="room in filteredRooms" :key="room.id">
          <td>{{ room.room_number }}</td>
          <td>{{ capacityTitles[room.capacity] }}</td>
          <td>{{ room.floor }}</td>
          <td>{{ room.phone_number }}</td>
          <td>{{ room.price_per_night }} ₽</td>
          <td>
            <v-chip :color="isFree(room.id) ? 'green' : 'red'" size="small">
              {{ isFree(room.id) ? 'Свободен' : 'Занят' }}
            </v-chip>
          </td>
          <td>
            <v-btn icon="mdi-pencil" variant="text" size="small" @click="openEdit(room)" />
          </td>
        </tr>
        <tr v-if="!filteredRooms.length">
          <td colspan="7">Номеров нет</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="480">
      <v-card :title="editingId ? 'Редактирование номера' : 'Новый номер'">
        <v-card-text>
          <v-text-field v-model="form.room_number" label="Номер комнаты" />
          <v-select
            v-model="form.capacity"
            :items="capacityItems"
            item-title="title"
            item-value="value"
            label="Вместительность"
          />
          <v-text-field v-model="form.floor" label="Этаж" type="number" />
          <v-text-field v-model="form.phone_number" label="Телефон" />
          <v-text-field v-model="form.price_per_night" label="Цена за сутки" type="number" />
          <v-alert v-if="formError" type="error" :text="formError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" :disabled="saving" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { errorText } from '@/api/errors'

export default {
  name: 'RoomsView',
  data() {
    return {
      rooms: [],
      freeIds: [],
      filterFloor: null,
      filterCapacity: null,
      capacityItems: [
        { title: 'одноместный', value: 1 },
        { title: 'двухместный', value: 2 },
        { title: 'трёхместный', value: 3 }
      ],
      capacityTitles: { 1: 'одноместный', 2: 'двухместный', 3: 'трёхместный' },
      dialog: false,
      editingId: null,
      form: {},
      error: '',
      formError: '',
      saving: false
    }
  },
  computed: {
    floors() {
      return [...new Set(this.rooms.map((r) => r.floor))].sort((a, b) => a - b)
    },
    filteredRooms() {
      return this.rooms.filter(
        (r) =>
          (this.filterFloor === null || r.floor === this.filterFloor) &&
          (this.filterCapacity === null || r.capacity === this.filterCapacity)
      )
    }
  },
  methods: {
    isFree(id) {
      return this.freeIds.includes(id)
    },
    async fetchRooms() {
      try {
        const response = await http.get('/api/rooms/')
        this.rooms = response.data
      } catch (e) {
        this.error = errorText(e)
      }
    },
    async fetchFree() {
      try {
        const response = await http.get('/api/queries/free-rooms/')
        this.freeIds = response.data.free_rooms.map((r) => r.id)
      } catch (e) {
        this.error = errorText(e)
      }
    },
    openCreate() {
      this.editingId = null
      this.form = {
        room_number: '',
        capacity: null,
        floor: '',
        phone_number: '',
        price_per_night: ''
      }
      this.formError = ''
      this.dialog = true
    },
    openEdit(room) {
      this.editingId = room.id
      this.form = { ...room }
      this.formError = ''
      this.dialog = true
    },
    async save() {
      if (this.saving) return
      this.saving = true
      this.formError = ''
      const payload = {
        room_number: this.form.room_number,
        capacity: this.form.capacity,
        floor: this.form.floor,
        phone_number: this.form.phone_number,
        price_per_night: this.form.price_per_night
      }
      try {
        if (this.editingId) {
          await http.patch(`/api/rooms/${this.editingId}/`, payload)
        } else {
          await http.post('/api/rooms/', payload)
        }
        this.dialog = false
        await this.fetchRooms()
        await this.fetchFree()
      } catch (e) {
        this.formError = errorText(e)
      } finally {
        this.saving = false
      }
    }
  },
  mounted() {
    this.fetchRooms()
    this.fetchFree()
  }
}
</script>
