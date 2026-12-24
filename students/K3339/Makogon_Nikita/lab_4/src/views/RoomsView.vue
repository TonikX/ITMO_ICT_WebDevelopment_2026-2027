<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { extractApiError } from '../api/client'
import ConfirmDialog from '../components/ConfirmDialog.vue'

const tab = ref('rooms')
const loading = ref(false)
const error = ref('')

const rooms = ref([])
const freeRoomIds = ref(new Set())
const freeCount = ref(0)
const totalCount = ref(0)
const onlyFree = ref(false)

const roomTypesWithRooms = ref([])
const floorsWithRooms = ref([])


const sortBy = ref([{ key: 'room_number', order: 'asc' }])

// Диалог номера
const roomDialog = ref(false)
const roomFormError = ref('')
const roomSaving = ref(false)
const editingRoomId = ref(null)
const roomForm = ref({ room_number: '', phone: '', floor: null, room_type: null })

// Диалог типа номера
const typeDialog = ref(false)
const typeFormError = ref('')
const typeSaving = ref(false)
const editingTypeId = ref(null)
const typeForm = ref({ name: '', capacity: 1, price_per_day: '' })

// Диалог этажа
const floorDialog = ref(false)
const floorFormError = ref('')
const floorSaving = ref(false)
const floorForm = ref({ number: '' })

// Подтверждение удаления
const deleteDialog = ref(false)
const deleteLoading = ref(false)
const deleteTarget = ref(null)

const roomHeaders = [
  { title: 'Номер', key: 'room_number' },
  { title: 'Телефон', key: 'phone' },
  { title: 'Этаж', key: 'floor_number' },
  {
    title: 'Тип номера',
    key: 'room_type_name',
    sortRaw: (a, b) => (Number(a.capacity) || 0) - (Number(b.capacity) || 0),
  },
  { title: 'Вместимость', key: 'capacity' },
  {
    title: 'Цена / сутки',
    key: 'price_per_day',
    sort: (a, b) => Number(a) - Number(b),
  },
  { title: 'Статус', key: 'is_free' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

const roomTypesMap = computed(() => {
  const map = new Map()
  for (const rt of roomTypesWithRooms.value) {
    map.set(rt.id, rt)
  }
  return map
})

const displayedRooms = computed(() => {
  const enriched = rooms.value.map((r) => ({
    ...r,
    capacity: roomTypesMap.value.get(r.room_type)?.capacity ?? '—',
    is_free: freeRoomIds.value.has(r.id),
  }))
  return onlyFree.value ? enriched.filter((r) => r.is_free) : enriched
})

async function loadAll() {
  loading.value = true
  error.value = ''
  try {
    const [roomsRes, freeRes, typesRes, floorsRes] = await Promise.all([
      api.get('/api/rooms/'),
      api.get('/api/analytics/free-rooms/'),
      api.get('/api/room-types/with-rooms/'),
      api.get('/api/floors/with-rooms/'),
    ])
    rooms.value = roomsRes.data
    freeCount.value = freeRes.data.free_rooms_count
    totalCount.value = freeRes.data.total_rooms_count
    freeRoomIds.value = new Set(freeRes.data.free_rooms.map((r) => r.id))
    roomTypesWithRooms.value = typesRes.data
    floorsWithRooms.value = floorsRes.data
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить номерной фонд.')
  } finally {
    loading.value = false
  }
}

function openCreateRoom() {
  editingRoomId.value = null
  roomFormError.value = ''
  roomForm.value = {
    room_number: '',
    phone: '',
    floor: floorsWithRooms.value[0]?.id ?? null,
    room_type: roomTypesWithRooms.value[0]?.id ?? null,
  }
  roomDialog.value = true
}

function openEditRoom(item) {
  editingRoomId.value = item.id
  roomFormError.value = ''
  roomForm.value = {
    room_number: item.room_number,
    phone: item.phone,
    floor: item.floor,
    room_type: item.room_type,
  }
  roomDialog.value = true
}

async function saveRoom() {
  roomFormError.value = ''
  roomSaving.value = true
  try {
    const payload = {
      room_number: roomForm.value.room_number.trim(),
      phone: roomForm.value.phone.trim(),
      floor: roomForm.value.floor,
      room_type: roomForm.value.room_type,
    }
    if (editingRoomId.value) {
      await api.patch(`/api/rooms/${editingRoomId.value}/`, payload)
    } else {
      await api.post('/api/rooms/', payload)
    }
    roomDialog.value = false
    await loadAll()
  } catch (err) {
    roomFormError.value = extractApiError(err, 'Не удалось сохранить номер.')
  } finally {
    roomSaving.value = false
  }
}

function openCreateType() {
  editingTypeId.value = null
  typeFormError.value = ''
  typeForm.value = { name: '', capacity: 1, price_per_day: '' }
  typeDialog.value = true
}

function openEditType(rt) {
  editingTypeId.value = rt.id
  typeFormError.value = ''
  typeForm.value = {
    name: rt.name,
    capacity: rt.capacity,
    price_per_day: rt.price_per_day,
  }
  typeDialog.value = true
}

async function saveType() {
  typeFormError.value = ''
  typeSaving.value = true
  try {
    const payload = {
      name: typeForm.value.name.trim(),
      capacity: Number(typeForm.value.capacity),
      price_per_day: typeForm.value.price_per_day,
    }
    if (editingTypeId.value) {
      await api.patch(`/api/room-types/${editingTypeId.value}/`, payload)
    } else {
      await api.post('/api/room-types/', payload)
    }
    typeDialog.value = false
    await loadAll()
  } catch (err) {
    typeFormError.value = extractApiError(err, 'Не удалось сохранить тип номера.')
  } finally {
    typeSaving.value = false
  }
}

function openCreateFloor() {
  floorFormError.value = ''
  floorForm.value = { number: '' }
  floorDialog.value = true
}

async function saveFloor() {
  floorFormError.value = ''
  floorSaving.value = true
  try {
    await api.post('/api/floors/', { number: Number(floorForm.value.number) })
    floorDialog.value = false
    await loadAll()
  } catch (err) {
    floorFormError.value = extractApiError(err, 'Не удалось добавить этаж.')
  } finally {
    floorSaving.value = false
  }
}

function askDelete(url, label) {
  deleteTarget.value = { url, label }
  deleteDialog.value = true
}

async function confirmDelete() {
  if (!deleteTarget.value) return
  deleteLoading.value = true
  error.value = ''
  try {
    await api.delete(deleteTarget.value.url)
    deleteDialog.value = false
    await loadAll()
  } catch (err) {
    deleteDialog.value = false
    error.value = extractApiError(
      err,
      'Не удалось удалить запись. Возможно, с ней связаны номера, проживания или расписание.'
    )
  } finally {
    deleteLoading.value = false
  }
}

onMounted(loadAll)
</script>

<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <div>
        <h1 class="text-h5 font-weight-bold">Номерной фонд и справочники</h1>
        <div class="text-body-2 text-medium-emphasis">
          Свободно номеров: <strong>{{ freeCount }}</strong> из <strong>{{ totalCount }}</strong>
        </div>
      </div>
      <v-btn variant="outlined" prepend-icon="mdi-refresh" :loading="loading" @click="loadAll">
        Обновить
      </v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" closable class="mb-4" @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="1">
      <v-tabs v-model="tab" color="primary">
        <v-tab value="rooms" prepend-icon="mdi-bed">Номера ({{ rooms.length }})</v-tab>
        <v-tab value="types" prepend-icon="mdi-tag-multiple">Типы номеров ({{ roomTypesWithRooms.length }})</v-tab>
        <v-tab value="floors" prepend-icon="mdi-stairs">Этажи ({{ floorsWithRooms.length }})</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <!-- Номера -->
        <v-window-item value="rooms" class="pa-4">
          <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-3">
            <v-switch
              v-model="onlyFree"
              label="Только свободные номера"
              color="primary"
              hide-details
              density="compact"
            />
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreateRoom">
              Добавить номер
            </v-btn>
          </div>

          <v-data-table
            v-model:sort-by="sortBy"
            must-sort
            :headers="roomHeaders"
            :items="displayedRooms"
            :loading="loading"
            density="comfortable"
          >
            <template #item.price_per_day="{ item }">
              {{ item.price_per_day }} ₽
            </template>
            <template #item.is_free="{ item }">
              <v-chip :color="item.is_free ? 'success' : 'warning'" size="small" variant="tonal">
                {{ item.is_free ? 'Свободен' : 'Занят' }}
              </v-chip>
            </template>
            <template #item.actions="{ item }">
              <v-btn icon="mdi-pencil" size="small" variant="text" @click="openEditRoom(item)" />
              <v-btn
                icon="mdi-delete"
                size="small"
                variant="text"
                color="error"
                @click="askDelete(`/api/rooms/${item.id}/`, `номер ${item.room_number}`)"
              />
            </template>
          </v-data-table>
        </v-window-item>

        <!-- Типы номеров (1:N) -->
        <v-window-item value="types" class="pa-4">
          <div class="d-flex justify-end mb-3">
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreateType">
              Добавить тип номера
            </v-btn>
          </div>

          <v-expansion-panels variant="accordion">
            <v-expansion-panel v-for="rt in roomTypesWithRooms" :key="rt.id">
              <v-expansion-panel-title>
                <div class="d-flex flex-wrap align-center justify-space-between w-100 pr-4 ga-2">
                  <div>
                    <strong>{{ rt.name }}</strong>
                    <span class="text-body-2 text-medium-emphasis ml-3">
                      Мест: {{ rt.capacity }} · {{ rt.price_per_day }} ₽/сутки
                    </span>
                  </div>
                  <v-chip size="small" color="primary" variant="tonal">
                    Номеров: {{ rt.rooms.length }}
                  </v-chip>
                </div>
              </v-expansion-panel-title>
              <v-expansion-panel-text>
                <div class="d-flex justify-end ga-2 mb-3">
                  <v-btn size="small" variant="outlined" prepend-icon="mdi-pencil" @click="openEditType(rt)">
                    Редактировать
                  </v-btn>
                  <v-btn
                    size="small"
                    variant="outlined"
                    color="error"
                    prepend-icon="mdi-delete"
                    @click="askDelete(`/api/room-types/${rt.id}/`, `тип «${rt.name}»`)"
                  >
                    Удалить
                  </v-btn>
                </div>
                <v-table v-if="rt.rooms.length" density="compact">
                  <thead>
                    <tr>
                      <th>Номер</th>
                      <th>Этаж</th>
                      <th>Телефон</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="r in rt.rooms" :key="r.id">
                      <td>{{ r.room_number }}</td>
                      <td>{{ r.floor_number }}</td>
                      <td>{{ r.phone }}</td>
                    </tr>
                  </tbody>
                </v-table>
                <div v-else class="text-body-2 text-medium-emphasis">Номеров этого типа пока нет.</div>
              </v-expansion-panel-text>
            </v-expansion-panel>
          </v-expansion-panels>
        </v-window-item>

        <!-- Этажи (1:N) -->
        <v-window-item value="floors" class="pa-4">
          <div class="d-flex justify-end mb-3">
            <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreateFloor">
              Добавить этаж
            </v-btn>
          </div>

          <v-expansion-panels variant="accordion">
            <v-expansion-panel v-for="fl in floorsWithRooms" :key="fl.id">
              <v-expansion-panel-title>
                <div class="d-flex align-center justify-space-between w-100 pr-4">
                  <strong>Этаж {{ fl.number }}</strong>
                  <v-chip size="small" color="secondary" variant="tonal">
                    Номеров: {{ fl.rooms.length }}
                  </v-chip>
                </div>
              </v-expansion-panel-title>
              <v-expansion-panel-text>
                <div class="d-flex justify-end mb-3">
                  <v-btn
                    size="small"
                    variant="outlined"
                    color="error"
                    prepend-icon="mdi-delete"
                    @click="askDelete(`/api/floors/${fl.id}/`, `этаж ${fl.number}`)"
                  >
                    Удалить этаж
                  </v-btn>
                </div>
                <v-table v-if="fl.rooms.length" density="compact">
                  <thead>
                    <tr>
                      <th>Номер</th>
                      <th>Тип</th>
                      <th>Телефон</th>
                      <th>Цена / сутки</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="r in fl.rooms" :key="r.id">
                      <td>{{ r.room_number }}</td>
                      <td>{{ r.room_type_name }}</td>
                      <td>{{ r.phone }}</td>
                      <td>{{ r.price_per_day }} ₽</td>
                    </tr>
                  </tbody>
                </v-table>
                <div v-else class="text-body-2 text-medium-emphasis">На этом этаже номеров пока нет.</div>
              </v-expansion-panel-text>
            </v-expansion-panel>
          </v-expansion-panels>
        </v-window-item>
      </v-window>
    </v-card>

    <!-- Диалог создания/редактирования номера -->
    <v-dialog v-model="roomDialog" max-width="480">
      <v-card class="pa-4">
        <v-card-title>{{ editingRoomId ? 'Редактировать номер' : 'Новый номер' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="roomFormError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ roomFormError }}
          </v-alert>
          <v-text-field v-model="roomForm.room_number" label="Номер комнаты" variant="outlined" density="compact" class="mb-2" />
          <v-text-field v-model="roomForm.phone" label="Внутренний телефон" variant="outlined" density="compact" class="mb-2" />
          <v-select
            v-model="roomForm.floor"
            :items="floorsWithRooms"
            item-title="number"
            item-value="id"
            label="Этаж"
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-select
            v-model="roomForm.room_type"
            :items="roomTypesWithRooms"
            item-title="name"
            item-value="id"
            label="Тип номера"
            variant="outlined"
            density="compact"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="roomDialog = false">Отмена</v-btn>
          <v-btn color="primary" variant="flat" :loading="roomSaving" @click="saveRoom">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог типа номера -->
    <v-dialog v-model="typeDialog" max-width="460">
      <v-card class="pa-4">
        <v-card-title>{{ editingTypeId ? 'Редактировать тип' : 'Новый тип номера' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="typeFormError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ typeFormError }}
          </v-alert>
          <v-text-field v-model="typeForm.name" label="Название" variant="outlined" density="compact" class="mb-2" />
          <v-text-field
            v-model.number="typeForm.capacity"
            label="Вместимость (1–3)"
            type="number"
            min="1"
            max="3"
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-text-field
            v-model="typeForm.price_per_day"
            label="Стоимость за сутки (₽)"
            type="number"
            step="0.01"
            variant="outlined"
            density="compact"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="typeDialog = false">Отмена</v-btn>
          <v-btn color="primary" variant="flat" :loading="typeSaving" @click="saveType">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог этажа -->
    <v-dialog v-model="floorDialog" max-width="380">
      <v-card class="pa-4">
        <v-card-title>Новый этаж</v-card-title>
        <v-card-text>
          <v-alert v-if="floorFormError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ floorFormError }}
          </v-alert>
          <v-text-field v-model.number="floorForm.number" label="Номер этажа" type="number" min="1" variant="outlined" density="compact" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="floorDialog = false">Отмена</v-btn>
          <v-btn color="primary" variant="flat" :loading="floorSaving" @click="saveFloor">Добавить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmDialog
      v-model="deleteDialog"
      title="Удаление записи"
      :message="`Удалить ${deleteTarget?.label || 'выбранную запись'}?`"
      :loading="deleteLoading"
      @confirm="confirmDelete"
    />
  </div>
</template>