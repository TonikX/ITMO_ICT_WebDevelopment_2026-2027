<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { extractApiError } from '../api/client'
import ConfirmDialog from '../components/ConfirmDialog.vue'

const DAYS = [
  { value: 1, title: 'Понедельник', short: 'Пн' },
  { value: 2, title: 'Вторник', short: 'Вт' },
  { value: 3, title: 'Среда', short: 'Ср' },
  { value: 4, title: 'Четверг', short: 'Чт' },
  { value: 5, title: 'Пятница', short: 'Пт' },
  { value: 6, title: 'Суббота', short: 'Сб' },
  { value: 7, title: 'Воскресенье', short: 'Вс' },
]

const tab = ref('matrix')
const loading = ref(false)
const error = ref('')

const schedules = ref([])
const staffWithSchedule = ref([])
const floors = ref([])
const clients = ref([])

// Форма смены
const dialog = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = ref({ staff: null, floor: null, day_of_week: 1 })

// Удаление
const deleteDialog = ref(false)
const deleteLoading = ref(false)
const deleteTarget = ref(null)

// Справка "Кто убирал номер клиента"
const cleanerQuery = ref({ client_id: null, day_of_week: 1, date: '' })
const cleanerLoading = ref(false)
const cleanerError = ref('')
const cleanerResult = ref(null)

const activeStaffOptions = computed(() =>
  staffWithSchedule.value
    .filter((s) => s.is_active)
    .map((s) => ({
      id: s.id,
      title: [s.last_name, s.first_name, s.patronymic].filter(Boolean).join(' '),
    }))
)

const clientOptions = computed(() =>
  clients.value.map((c) => ({
    id: c.id,
    title: `${c.last_name} ${c.first_name}${c.patronymic ? ' ' + c.patronymic : ''} (${c.passport_number})`,
  }))
)

// Матрица: ключ `${floorId}-${dayValue}` -> объект расписания
const scheduleMatrix = computed(() => {
  const map = new Map()
  for (const s of schedules.value) {
    map.set(`${s.floor}-${s.day_of_week}`, s)
  }
  return map
})

function getCell(floorId, dayValue) {
  return scheduleMatrix.value.get(`${floorId}-${dayValue}`) || null
}

async function loadAll() {
  loading.value = true
  error.value = ''
  try {
    const [schedRes, staffRes, floorsRes, clientsRes] = await Promise.all([
      api.get('/api/schedules/'),
      api.get('/api/staff/with-schedule/'),
      api.get('/api/floors/'),
      api.get('/api/clients/'),
    ])
    schedules.value = schedRes.data
    staffWithSchedule.value = staffRes.data
    floors.value = floorsRes.data
    clients.value = clientsRes.data
    if (!cleanerQuery.value.client_id && clients.value.length) {
      cleanerQuery.value.client_id = clients.value[0].id
    }
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить расписание уборки.')
  } finally {
    loading.value = false
  }
}

function openCreate(floorId = null, dayValue = 1) {
  editingId.value = null
  formError.value = ''
  form.value = {
    staff: activeStaffOptions.value[0]?.id ?? null,
    floor: floorId ?? floors.value[0]?.id ?? null,
    day_of_week: dayValue,
  }
  dialog.value = true
}

function openEdit(entry) {
  editingId.value = entry.id
  formError.value = ''
  form.value = {
    staff: entry.staff,
    floor: entry.floor,
    day_of_week: entry.day_of_week,
  }
  dialog.value = true
}

async function saveSchedule() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      staff: form.value.staff,
      floor: form.value.floor,
      day_of_week: Number(form.value.day_of_week),
    }
    if (editingId.value) {
      await api.patch(`/api/schedules/${editingId.value}/`, payload)
    } else {
      await api.post('/api/schedules/', payload)
    }
    dialog.value = false
    await loadAll()
  } catch (err) {
    formError.value = extractApiError(err, 'Не удалось сохранить смену.')
  } finally {
    saving.value = false
  }
}

function askDelete(entry) {
  deleteTarget.value = entry
  deleteDialog.value = true
}

async function confirmDelete() {
  if (!deleteTarget.value) return
  deleteLoading.value = true
  error.value = ''
  try {
    await api.delete(`/api/schedules/${deleteTarget.value.id}/`)
    deleteDialog.value = false
    await loadAll()
  } catch (err) {
    deleteDialog.value = false
    error.value = extractApiError(err, 'Не удалось удалить смену.')
  } finally {
    deleteLoading.value = false
  }
}

async function findCleaner() {
  cleanerError.value = ''
  cleanerResult.value = null
  if (!cleanerQuery.value.client_id) {
    cleanerError.value = 'Выберите клиента.'
    return
  }
  cleanerLoading.value = true
  try {
    const params = {
      client_id: cleanerQuery.value.client_id,
      day_of_week: cleanerQuery.value.day_of_week,
    }
    if (cleanerQuery.value.date) {
      params.date = cleanerQuery.value.date
    }
    const { data } = await api.get('/api/analytics/client-cleaner/', { params })
    cleanerResult.value = data
  } catch (err) {
    cleanerError.value = extractApiError(err, 'Не удалось определить служащего.')
  } finally {
    cleanerLoading.value = false
  }
}

onMounted(loadAll)
</script>

<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <h1 class="text-h5 font-weight-bold">Расписание уборки этажей</h1>
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreate()">
        Назначить смену
      </v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" closable class="mb-4" @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="1" class="mb-5">
      <v-tabs v-model="tab" color="primary">
        <v-tab value="matrix" prepend-icon="mdi-table">По этажам и дням недели</v-tab>
        <v-tab value="by-staff" prepend-icon="mdi-account-clock">По сотрудникам (M:M)</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <!-- Матрица этажей x дней -->
        <v-window-item value="matrix" class="pa-4">
          <v-table density="comfortable">
            <thead>
              <tr>
                <th>Этаж</th>
                <th v-for="day in DAYS" :key="day.value">{{ day.short }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="fl in floors" :key="fl.id">
                <td class="font-weight-bold">Этаж {{ fl.number }}</td>
                <td v-for="day in DAYS" :key="day.value" class="pa-2">
                  <template v-if="getCell(fl.id, day.value)">
                    <div class="d-flex flex-column ga-1">
                      <v-chip size="small" color="primary" variant="tonal" @click="openEdit(getCell(fl.id, day.value))">
                        {{ getCell(fl.id, day.value).staff_name }}
                      </v-chip>
                      <div>
                        <v-btn
                          icon="mdi-pencil"
                          size="x-small"
                          variant="text"
                          @click="openEdit(getCell(fl.id, day.value))"
                        />
                        <v-btn
                          icon="mdi-delete"
                          size="x-small"
                          variant="text"
                          color="error"
                          @click="askDelete(getCell(fl.id, day.value))"
                        />
                      </div>
                    </div>
                  </template>
                  <v-btn
                    v-else
                    size="x-small"
                    variant="text"
                    color="grey"
                    prepend-icon="mdi-plus"
                    @click="openCreate(fl.id, day.value)"
                  >
                    Назначить
                  </v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-window-item>

        <!-- По сотрудникам -->
        <v-window-item value="by-staff" class="pa-4">
          <v-row>
            <v-col v-for="st in staffWithSchedule" :key="st.id" cols="12" md="6">
              <v-card variant="outlined" class="pa-4">
                <div class="d-flex align-center justify-space-between mb-2">
                  <strong>{{ st.last_name }} {{ st.first_name }} {{ st.patronymic }}</strong>
                  <v-chip :color="st.is_active ? 'success' : 'grey'" size="x-small" variant="tonal">
                    {{ st.is_active ? 'Работает' : 'Уволен' }}
                  </v-chip>
                </div>
                <div v-if="st.cleaning_schedules?.length" class="d-flex flex-wrap ga-2">
                  <v-chip
                    v-for="cs in st.cleaning_schedules"
                    :key="cs.id || cs"
                    size="small"
                    color="secondary"
                    variant="tonal"
                  >
                    <template v-if="typeof cs === 'object'">
                      {{ cs.day_of_week_display }} — этаж {{ cs.floor?.number }}
                    </template>
                    <template v-else>Смена #{{ cs }}</template>
                  </v-chip>
                </div>
                <div v-else class="text-body-2 text-medium-emphasis">Смены не назначены.</div>
              </v-card>
            </v-col>
          </v-row>
        </v-window-item>
      </v-window>
    </v-card>

    <!-- Справка: кто убирал номер клиента -->
    <v-card elevation="1" class="pa-5">
      <div class="text-subtitle-1 font-weight-bold mb-3">
        Справка: кто из служащих убирал номер клиента
      </div>
      <v-row align="center">
        <v-col cols="12" md="4">
          <v-select
            v-model="cleanerQuery.client_id"
            :items="clientOptions"
            item-title="title"
            item-value="id"
            label="Клиент"
            variant="outlined"
            density="compact"
            hide-details
          />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-select
            v-model="cleanerQuery.day_of_week"
            :items="DAYS"
            item-title="title"
            item-value="value"
            label="День недели"
            variant="outlined"
            density="compact"
            hide-details
          />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-text-field
            v-model="cleanerQuery.date"
            label="Дата (необязательно)"
            type="date"
            clearable
            variant="outlined"
            density="compact"
            hide-details
          />
        </v-col>
        <v-col cols="12" md="2">
          <v-btn color="primary" block :loading="cleanerLoading" @click="findCleaner">Найти</v-btn>
        </v-col>
      </v-row>

      <v-alert v-if="cleanerError" type="warning" variant="tonal" density="compact" class="mt-4">
        {{ cleanerError }}
      </v-alert>

      <v-alert v-if="cleanerResult" type="success" variant="tonal" class="mt-4">
        <div>
          <strong>Служащий:</strong>
          {{ cleanerResult.staff.last_name }} {{ cleanerResult.staff.first_name }} {{ cleanerResult.staff.patronymic }}
        </div>
        <div class="text-body-2 mt-1">
          Номер {{ cleanerResult.room_number }} (этаж {{ cleanerResult.floor }}) ·
          {{ cleanerResult.day_of_week_display }}
        </div>
      </v-alert>
    </v-card>

    <!-- Диалог смены -->
    <v-dialog v-model="dialog" max-width="460">
      <v-card class="pa-4">
        <v-card-title>{{ editingId ? 'Изменить смену' : 'Назначить смену' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-select
            v-model="form.staff"
            :items="activeStaffOptions"
            item-title="title"
            item-value="id"
            label="Действующий сотрудник"
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-select
            v-model="form.floor"
            :items="floors"
            item-title="number"
            item-value="id"
            label="Этаж"
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-select
            v-model="form.day_of_week"
            :items="DAYS"
            item-title="title"
            item-value="value"
            label="День недели"
            variant="outlined"
            density="compact"
          />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" variant="flat" :loading="saving" @click="saveSchedule">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmDialog
      v-model="deleteDialog"
      title="Удалить смену"
      :message="`Снять ${deleteTarget?.staff_name || ''} с этажа ${deleteTarget?.floor_number || ''} (${deleteTarget?.day_of_week_display || ''})?`"
      :loading="deleteLoading"
      @confirm="confirmDelete"
    />
  </div>
</template>