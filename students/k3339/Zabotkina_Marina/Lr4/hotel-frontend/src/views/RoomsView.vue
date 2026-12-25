<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-end mb-2 ga-3">
      <div>
        <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
        <h1 class="kasumori-page-title">Номерной фонд</h1>
      </div>
      <div class="d-flex align-center ga-3">
        <span class="ks-badge ks-badge-success" style="height: 42px; padding: 0 16px;">
          Свободно: {{ freeStats.free_rooms_count ?? 0 }} из {{ freeStats.total_rooms_count ?? rooms.length }}
        </span>
        <v-btn height="42" class="kasumori-btn" prepend-icon="mdi-plus" @click="openCreateDialog">
          Добавить номер
        </v-btn>
      </div>
    </div>
    <hr class="kasumori-divider" />

    <v-alert v-if="errorMsg" variant="flat" class="kasumori-alert-error mb-4" closable @click:close="errorMsg = ''">
      {{ errorMsg }}
    </v-alert>

    <v-card class="kasumori-card pa-4 mb-4">
      <div class="d-flex flex-wrap align-center justify-space-between ga-3">
        <v-switch
          v-model="onlyFree"
          label="Показать только свободные номера"
          color="#3A4D39"
          hide-details
          density="compact"
        />
        <div style="width: 280px;">
          <v-text-field
            v-model="search"
            placeholder="Поиск по номеру или телефону"
            prepend-inner-icon="mdi-magnify"
            variant="outlined"
            density="compact"
            single-line
            hide-details
            class="kasumori-input"
          />
        </div>
      </div>
    </v-card>

    <v-table class="kasumori-table">
      <thead>
        <tr>
          <th>Комната</th>
          <th>Этаж</th>
          <th>Тип номера</th>
          <th>Мест</th>
          <th>Цена / сутки</th>
          <th>Телефон</th>
          <th>Статус</th>
          <th class="text-right">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="room in filteredRooms" :key="room.room_id">
          <td style="white-space: nowrap;"><strong>№ {{ room.room_number }}</strong></td>
          <td style="white-space: nowrap;">Этаж {{ room.floor_number }}</td>
          <td>{{ room.type_info?.type_name }}</td>
          <td>{{ room.type_info?.capacity }}</td>
          <td style="color: #3A4D39; font-weight: 700; white-space: nowrap;">
            {{ Number(room.type_info?.price_per_day || 0).toLocaleString('ru-RU') }} ₽
          </td>
          <td style="white-space: nowrap;">{{ room.phone_number }}</td>
          <td>
            <span :class="room.is_free ? 'ks-badge ks-badge-success' : 'ks-badge ks-badge-error'">
              {{ room.is_free ? 'Свободен' : 'Занят' }}
            </span>
          </td>
          <td class="text-right">
            <div class="d-inline-flex align-center justify-end ga-1" style="white-space: nowrap;">
              <v-btn size="small" variant="text" color="#3A4D39" @click="openHistoryDialog(room)">
                Жильцы
              </v-btn>
              <v-btn size="small" variant="text" color="#4B4843" @click="openEditDialog(room)">
                Изменить
              </v-btn>
              <v-btn size="small" variant="text" color="#C25E3E" @click="deleteRoom(room)">
                Удалить
              </v-btn>
            </div>
          </td>
        </tr>
        <tr v-if="!filteredRooms.length">
          <td colspan="8" class="text-center py-6" style="color: #99948D;">Номера не найдены</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="formDialog" max-width="480">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-4">
          {{ editingRoom ? `Редактировать номер №${editingRoom.room_number}` : 'Новый номер' }}
        </div>

        <v-alert v-if="modalError" variant="flat" class="kasumori-alert-error mb-4 text-body-2">
          {{ modalError }}
        </v-alert>

        <v-form @submit.prevent="saveRoom">
          <div class="mb-3">
            <label class="kasumori-label">Номер комнаты</label>
            <v-text-field
              v-model="roomForm.room_number"
              placeholder="101"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
              required
            />
          </div>
          <div class="mb-3">
            <label class="kasumori-label">Внутренний телефон</label>
            <v-text-field
              v-model="roomForm.phone_number"
              placeholder="1001"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
              required
            />
          </div>
          <div class="mb-3">
            <label class="kasumori-label">Этаж</label>
            <v-select
              v-model="roomForm.floor"
              :items="floors"
              :item-title="(f) => `Этаж ${f.floor_number}`"
              item-value="floor_id"
              placeholder="Выберите этаж"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
            />
          </div>
          <div class="mb-5">
            <label class="kasumori-label">Тип номера</label>
            <v-select
              v-model="roomForm.type"
              :items="roomTypes"
              :item-title="(t) => `${t.type_name} (${t.price_per_day} ₽/сут.)`"
              item-value="type_id"
              placeholder="Выберите тип"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
            />
          </div>
          <div class="d-flex justify-end ga-2">
            <v-btn class="kasumori-btn-outline" height="40" @click="formDialog = false">Отмена</v-btn>
            <v-btn
              type="submit"
              class="kasumori-btn"
              height="40"
              :loading="saving"
              :disabled="!roomForm.room_number || !roomForm.phone_number || !roomForm.floor || !roomForm.type"
            >
              Сохранить
            </v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>

    <v-dialog v-model="historyDialog" max-width="680">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-3">
          Клиенты в номере №{{ selectedRoom?.room_number }} за период
        </div>
        <v-row align="end" class="mb-4">
          <v-col cols="12" sm="4">
            <label class="kasumori-label">С даты</label>
            <v-text-field
              v-model="period.start_date"
              type="date"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
            />
          </v-col>
          <v-col cols="12" sm="4">
            <label class="kasumori-label">По дату</label>
            <v-text-field
              v-model="period.end_date"
              type="date"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
            />
          </v-col>
          <v-col cols="12" sm="4">
            <v-btn block height="40" class="kasumori-btn" @click="loadRoomClients">
              Показать
            </v-btn>
          </v-col>
        </v-row>

        <v-table class="kasumori-table mb-4">
          <thead>
            <tr>
              <th>ФИО</th>
              <th>Документ</th>
              <th>Город</th>
              <th>Телефон</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="cl in roomClients" :key="cl.client_id">
              <td><strong>{{ cl.last_name }} {{ cl.first_name }} {{ cl.middle_name || '' }}</strong></td>
              <td>{{ cl.doc_type_name }} {{ cl.doc_series || '' }} {{ cl.doc_number }}</td>
              <td>{{ cl.city_name }}</td>
              <td style="white-space: nowrap;">{{ cl.phone || '—' }}</td>
            </tr>
            <tr v-if="!roomClients.length">
              <td colspan="4" class="text-center py-4" style="color: #99948D;">
                За выбранный период проживаний не найдено
              </td>
            </tr>
          </tbody>
        </v-table>

        <div class="text-right">
          <v-btn class="kasumori-btn-outline" height="38" @click="historyDialog = false">Закрыть</v-btn>
        </div>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'

const rooms = ref([])
const floors = ref([])
const roomTypes = ref([])
const freeStats = ref({})
const onlyFree = ref(false)
const search = ref('')
const errorMsg = ref('')
const modalError = ref('')

const formDialog = ref(false)
const editingRoom = ref(null)
const saving = ref(false)
const roomForm = ref({ room_number: '', phone_number: '', floor: null, type: null })

const historyDialog = ref(false)
const selectedRoom = ref(null)
const roomClients = ref([])
const period = ref({ start_date: '', end_date: '' })

const filteredRooms = computed(() => {
  return rooms.value.filter((r) => {
    if (onlyFree.value && !r.is_free) return false
    if (search.value) {
      const q = search.value.toLowerCase()
      return (
        r.room_number.toLowerCase().includes(q) ||
        r.phone_number.toLowerCase().includes(q)
      )
    }
    return true
  })
})

function formatRoomError(err) {
  const data = err?.response?.data
  if (!data || typeof data !== 'object') return formatApiError(err)

  if (data.room_number) {
    const t = String(data.room_number).toLowerCase()
    if (t.includes('уже существует') || t.includes('already exists')) {
      return 'Номер с таким обозначением уже существует.'
    }
    return 'Проверьте номер комнаты.'
  }
  if (data.phone_number) {
    const t = String(data.phone_number).toLowerCase()
    if (t.includes('уже существует') || t.includes('already exists')) {
      return 'Этот внутренний телефон уже закреплён за другим номером.'
    }
    return 'Проверьте внутренний телефон.'
  }
  if (data.floor) return 'Выберите этаж.'
  if (data.type) return 'Выберите тип номера.'

  return formatApiError(err)
}

async function loadData() {
  try {
    const [rRes, fRes, rtRes, freeRes] = await Promise.all([
      api.get('/api/rooms/'),
      api.get('/api/floors/'),
      api.get('/api/room-types/'),
      api.get('/api/queries/free-rooms/'),
    ])
    rooms.value = rRes.data
    floors.value = fRes.data
    roomTypes.value = rtRes.data
    freeStats.value = freeRes.data
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

function openCreateDialog() {
  editingRoom.value = null
  modalError.value = ''
  roomForm.value = { room_number: '', phone_number: '', floor: null, type: null }
  formDialog.value = true
}

function openEditDialog(room) {
  editingRoom.value = room
  modalError.value = ''
  roomForm.value = {
    room_number: room.room_number,
    phone_number: room.phone_number,
    floor: room.floor,
    type: room.type,
  }
  formDialog.value = true
}

async function saveRoom() {
  modalError.value = ''
  errorMsg.value = ''
  saving.value = true
  try {
    if (editingRoom.value) {
      await api.patch(`/api/rooms/${editingRoom.value.room_id}/`, roomForm.value)
    } else {
      await api.post('/api/rooms/', roomForm.value)
    }
    formDialog.value = false
    await loadData()
  } catch (err) {
    modalError.value = formatRoomError(err)
  } finally {
    saving.value = false
  }
}

async function deleteRoom(room) {
  if (!confirm(`Удалить номер №${room.room_number}?`)) return
  errorMsg.value = ''
  try {
    await api.delete(`/api/rooms/${room.room_id}/`)
    await loadData()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

async function openHistoryDialog(room) {
  selectedRoom.value = room
  period.value = { start_date: '', end_date: '' }
  historyDialog.value = true
  await loadRoomClients()
}

async function loadRoomClients() {
  if (!selectedRoom.value) return
  try {
    const params = {}
    if (period.value.start_date && period.value.end_date) {
      params.start_date = period.value.start_date
      params.end_date = period.value.end_date
    }
    const res = await api.get(`/api/queries/room-clients/${selectedRoom.value.room_id}/`, { params })
    roomClients.value = res.data
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

onMounted(loadData)
</script>