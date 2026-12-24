<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import api, { extractApiError } from '../api/client'
import ConfirmDialog from '../components/ConfirmDialog.vue'

const stays = ref([])
const clients = ref([])
const rooms = ref([])
const loading = ref(false)
const error = ref('')
const filterMode = ref('active') // active | finished | all

// Заселение / редактирование
const dialog = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = ref({
  client: null,
  room: null,
  check_in_date: '',
  check_out_date: '',
  arrival_city: '',
  price_per_day: '',
})

// Выселение
const checkoutDialog = ref(false)
const checkoutSaving = ref(false)
const checkoutError = ref('')
const checkoutTarget = ref(null)
const checkoutDate = ref('')

// Удаление
const deleteDialog = ref(false)
const deleteLoading = ref(false)
const deleteTarget = ref(null)

const headers = [
  { title: 'Клиент', key: 'client_name' },
  { title: 'Номер', key: 'room_number' },
  { title: 'Заезд', key: 'check_in_date' },
  { title: 'Выезд', key: 'check_out_date' },
  { title: 'Город прибытия', key: 'arrival_city' },
  { title: 'Тариф / сутки', key: 'price_per_day' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

function todayISO() {
  const d = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

const clientOptions = computed(() =>
  clients.value.map((c) => ({
    id: c.id,
    title: `${c.last_name} ${c.first_name}${c.patronymic ? ' ' + c.patronymic : ''} (${c.passport_number})`,
  }))
)

const roomOptions = computed(() =>
  rooms.value.map((r) => ({
    id: r.id,
    title: `№ ${r.room_number} — ${r.room_type_name} (${r.price_per_day} ₽/сут.)`,
    price_per_day: r.price_per_day,
  }))
)

const filteredStays = computed(() => {
  if (filterMode.value === 'active') return stays.value.filter((s) => s.check_out_date === null)
  if (filterMode.value === 'finished') return stays.value.filter((s) => s.check_out_date !== null)
  return stays.value
})

// Автоподстановка тарифа при выборе комнаты во время нового заселения
watch(
  () => form.value.room,
  (roomId) => {
    if (!editingId.value && roomId) {
      const found = rooms.value.find((r) => r.id === roomId)
      if (found) {
        form.value.price_per_day = found.price_per_day
      }
    }
  }
)

async function loadData() {
  loading.value = true
  error.value = ''
  try {
    const [staysRes, clientsRes, roomsRes] = await Promise.all([
      api.get('/api/stays/'),
      api.get('/api/clients/'),
      api.get('/api/rooms/'),
    ])
    stays.value = staysRes.data
    clients.value = clientsRes.data
    rooms.value = roomsRes.data
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить проживания.')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  formError.value = ''
  const firstRoom = rooms.value[0] || null
  form.value = {
    client: clients.value[0]?.id ?? null,
    room: firstRoom?.id ?? null,
    check_in_date: todayISO(),
    check_out_date: '',
    arrival_city: '',
    price_per_day: firstRoom ? firstRoom.price_per_day : '',
  }
  dialog.value = true
}

function openEdit(item) {
  editingId.value = item.id
  formError.value = ''
  form.value = {
    client: item.client,
    room: item.room,
    check_in_date: item.check_in_date,
    check_out_date: item.check_out_date || '',
    arrival_city: item.arrival_city,
    price_per_day: item.price_per_day,
  }
  dialog.value = true
}

async function saveStay() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      client: form.value.client,
      room: form.value.room,
      check_in_date: form.value.check_in_date,
      check_out_date: form.value.check_out_date || null,
      arrival_city: form.value.arrival_city.trim(),
    }
    if (form.value.price_per_day !== '' && form.value.price_per_day !== null) {
      payload.price_per_day = form.value.price_per_day
    }
    if (editingId.value) {
      await api.patch(`/api/stays/${editingId.value}/`, payload)
    } else {
      await api.post('/api/stays/', payload)
    }
    dialog.value = false
    await loadData()
  } catch (err) {
    formError.value = extractApiError(err, 'Не удалось сохранить проживание.')
  } finally {
    saving.value = false
  }
}

function openCheckout(item) {
  checkoutTarget.value = item
  checkoutDate.value = todayISO()
  checkoutError.value = ''
  checkoutDialog.value = true
}

async function submitCheckout() {
  if (!checkoutTarget.value) return
  checkoutError.value = ''
  checkoutSaving.value = true
  try {
    await api.post(`/api/stays/${checkoutTarget.value.id}/check-out/`, {
      check_out_date: checkoutDate.value,
    })
    checkoutDialog.value = false
    await loadData()
  } catch (err) {
    checkoutError.value = extractApiError(err, 'Не удалось оформить выселение.')
  } finally {
    checkoutSaving.value = false
  }
}

function askDelete(item) {
  deleteTarget.value = item
  deleteDialog.value = true
}

async function confirmDelete() {
  if (!deleteTarget.value) return
  deleteLoading.value = true
  error.value = ''
  try {
    await api.delete(`/api/stays/${deleteTarget.value.id}/`)
    deleteDialog.value = false
    await loadData()
  } catch (err) {
    deleteDialog.value = false
    error.value = extractApiError(err, 'Не удалось удалить запись о проживании.')
  } finally {
    deleteLoading.value = false
  }
}

onMounted(loadData)
</script>

<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <h1 class="text-h5 font-weight-bold">Проживания (заселение и выселение)</h1>
      <v-btn color="primary" prepend-icon="mdi-key-plus" @click="openCreate">
        Оформить заселение
      </v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" closable class="mb-4" @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="1" class="pa-4">
      <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-3">
        <v-btn-toggle v-model="filterMode" mandatory color="primary" density="compact" variant="outlined">
          <v-btn value="active">Текущие</v-btn>
          <v-btn value="finished">Завершённые</v-btn>
          <v-btn value="all">Все</v-btn>
        </v-btn-toggle>
        <div class="text-body-2 text-medium-emphasis">Показано записей: {{ filteredStays.length }}</div>
      </div>

      <v-data-table :headers="headers" :items="filteredStays" :loading="loading" density="comfortable">
        <template #item.check_out_date="{ item }">
          <v-chip v-if="!item.check_out_date" color="success" size="small" variant="tonal">
            Проживает
          </v-chip>
          <span v-else>{{ item.check_out_date }}</span>
        </template>
        <template #item.price_per_day="{ item }">
          {{ item.price_per_day }} ₽
        </template>
        <template #item.actions="{ item }">
          <v-btn
            v-if="!item.check_out_date"
            size="small"
            color="warning"
            variant="tonal"
            class="mr-1"
            @click="openCheckout(item)"
          >
            Выселить
          </v-btn>
          <v-btn icon="mdi-pencil" size="small" variant="text" @click="openEdit(item)" />
          <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="askDelete(item)" />
        </template>
      </v-data-table>
    </v-card>

    <!-- Диалог заселения / редактирования -->
    <v-dialog v-model="dialog" max-width="520">
      <v-card class="pa-4">
        <v-card-title>{{ editingId ? 'Редактировать проживание' : 'Новое заселение' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-select
            v-model="form.client"
            :items="clientOptions"
            item-title="title"
            item-value="id"
            label="Клиент"
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-select
            v-model="form.room"
            :items="roomOptions"
            item-title="title"
            item-value="id"
            label="Номер"
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-text-field
            v-model="form.check_in_date"
            label="Дата поселения"
            type="date"
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-text-field
            v-model="form.check_out_date"
            label="Дата выселения (оставьте пустой для текущего проживания)"
            type="date"
            variant="outlined"
            density="compact"
            clearable
            class="mb-2"
          />
          <v-text-field
            v-model="form.arrival_city"
            label="Город прибытия"
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-text-field
            v-model="form.price_per_day"
            label="Стоимость суток (₽)"
            type="number"
            step="0.01"
            hint="Подставляется автоматически из типа номера"
            persistent-hint
            variant="outlined"
            density="compact"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" variant="flat" :loading="saving" @click="saveStay">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог выселения -->
    <v-dialog v-model="checkoutDialog" max-width="440">
      <v-card class="pa-4">
        <v-card-title>Выселение гостя</v-card-title>
        <v-card-text>
          <div class="text-body-2 mb-3">
            Клиент: <strong>{{ checkoutTarget?.client_name }}</strong><br />
            Номер: <strong>{{ checkoutTarget?.room_number }}</strong> (заезд {{ checkoutTarget?.check_in_date }})
          </div>
          <v-alert v-if="checkoutError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ checkoutError }}
          </v-alert>
          <v-text-field
            v-model="checkoutDate"
            label="Дата выселения"
            type="date"
            variant="outlined"
            density="compact"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="checkoutDialog = false">Отмена</v-btn>
          <v-btn color="warning" variant="flat" :loading="checkoutSaving" @click="submitCheckout">
            Подтвердить выселение
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmDialog
      v-model="deleteDialog"
      title="Удалить проживание"
      :message="`Удалить запись проживания клиента ${deleteTarget?.client_name || ''} в номере ${deleteTarget?.room_number || ''}?`"
      :loading="deleteLoading"
      @confirm="confirmDelete"
    />
  </div>
</template>