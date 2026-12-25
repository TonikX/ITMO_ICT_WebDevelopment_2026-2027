<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-end mb-2 ga-3">
      <div>
        <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
        <h1 class="kasumori-page-title">Расписание уборки</h1>
      </div>
      <v-btn height="42" class="kasumori-btn" prepend-icon="mdi-calendar-plus" @click="openCreateDialog">
        Назначить уборку
      </v-btn>
    </div>
    <hr class="kasumori-divider" />

    <v-alert v-if="errorMsg" variant="flat" class="kasumori-alert-error mb-4" closable @click:close="errorMsg = ''">
      {{ errorMsg }}
    </v-alert>

    <v-card class="kasumori-card pa-4 mb-4">
      <v-row>
        <v-col cols="12" sm="4">
          <label class="kasumori-label">Фильтр по дню недели</label>
          <v-select
            v-model="filterDay"
            :items="[{ value: null, title: 'Все дни' }, ...daysList]"
            item-title="title"
            item-value="value"
            variant="outlined"
            density="compact"
            single-line
            hide-details
            class="kasumori-input"
          />
        </v-col>
        <v-col cols="12" sm="4">
          <label class="kasumori-label">Фильтр по этажу</label>
          <v-select
            v-model="filterFloor"
            :items="[{ floor_id: null, label: 'Все этажи' }, ...floors.map(f => ({ floor_id: f.floor_id, label: `Этаж ${f.floor_number}` }))]"
            item-title="label"
            item-value="floor_id"
            variant="outlined"
            density="compact"
            single-line
            hide-details
            class="kasumori-input"
          />
        </v-col>
      </v-row>
    </v-card>

    <v-table class="kasumori-table">
      <thead>
        <tr>
          <th>День недели</th>
          <th>Этаж</th>
          <th>Служащий</th>
          <th class="text-right">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="sc in filteredSchedules" :key="sc.schedule_id">
          <td><span class="ks-badge ks-badge-muted">{{ sc.day_name }}</span></td>
          <td><strong>Этаж {{ sc.floor_number }}</strong></td>
          <td>{{ sc.employee_name }}</td>
          <td class="text-right">
            <div class="d-inline-flex align-center justify-end ga-2" style="white-space: nowrap;">
              <v-btn size="small" variant="text" color="#4B4843" @click="openEditDialog(sc)">
                Изменить
              </v-btn>
              <v-btn size="small" variant="text" color="#C25E3E" @click="deleteSchedule(sc)">
                Удалить
              </v-btn>
            </div>
          </td>
        </tr>
        <tr v-if="!filteredSchedules.length">
          <td colspan="4" class="text-center py-6" style="color: #99948D;">Записи в расписании не найдены</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="formDialog" max-width="480">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-4">
          {{ editingItem ? 'Изменить смену уборки' : 'Новое назначение уборки' }}
        </div>

        <v-alert v-if="modalError" variant="flat" class="kasumori-alert-error mb-4 text-body-2">
          {{ modalError }}
        </v-alert>

        <v-form @submit.prevent="saveSchedule">
          <div class="mb-3">
            <label class="kasumori-label">Служащий</label>
            <v-select
              v-model="scheduleForm.employee"
              :items="activeEmployees"
              :item-title="(e) => `${e.last_name} ${e.first_name} ${e.middle_name || ''}`"
              item-value="employee_id"
              placeholder="Выберите сотрудника"
              variant="outlined"
              density="compact"
              single-line
              hide-details
              class="kasumori-input"
            />
          </div>
          <div class="mb-3">
            <label class="kasumori-label">Этаж</label>
            <v-select
              v-model="scheduleForm.floor"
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
            <label class="kasumori-label">День недели</label>
            <v-select
              v-model="scheduleForm.day_of_week"
              :items="daysList"
              item-title="title"
              item-value="value"
              placeholder="Выберите день"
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
              :disabled="!scheduleForm.employee || !scheduleForm.floor || !scheduleForm.day_of_week"
            >
              Сохранить
            </v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'

const schedules = ref([])
const employees = ref([])
const floors = ref([])
const filterDay = ref(null)
const filterFloor = ref(null)
const errorMsg = ref('')
const modalError = ref('')

const formDialog = ref(false)
const editingItem = ref(null)
const saving = ref(false)
const scheduleForm = ref({ employee: null, floor: null, day_of_week: 1 })

const daysList = [
  { value: 1, title: 'Понедельник' },
  { value: 2, title: 'Вторник' },
  { value: 3, title: 'Среда' },
  { value: 4, title: 'Четверг' },
  { value: 5, title: 'Пятница' },
  { value: 6, title: 'Суббота' },
  { value: 7, title: 'Воскресенье' },
]

const activeEmployees = computed(() => employees.value.filter((e) => e.is_employed))

const filteredSchedules = computed(() => {
  return [...schedules.value]
    .filter((s) => {
      if (filterDay.value && s.day_of_week !== filterDay.value) return false
      if (filterFloor.value && s.floor !== filterFloor.value) return false
      return true
    })
    .sort((a, b) => a.day_of_week - b.day_of_week || a.floor_number - b.floor_number)
})

function formatScheduleError(err) {
  const raw = formatApiError(err)
  if ((raw.includes('floor') && raw.includes('day_of_week')) || raw.includes('unique_floor_day')) {
    return 'На этот этаж в выбранный день недели уже назначен другой служащий.'
  }
  if ((raw.includes('employee') && raw.includes('day_of_week')) || raw.includes('unique_emp_day')) {
    return 'Этот служащий в выбранный день недели уже занят на другом этаже.'
  }
  return raw
}

async function loadData() {
  try {
    const [scRes, empRes, flRes] = await Promise.all([
      api.get('/api/schedules/'),
      api.get('/api/employees/'),
      api.get('/api/floors/'),
    ])
    schedules.value = scRes.data
    employees.value = empRes.data
    floors.value = flRes.data
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

function openCreateDialog() {
  editingItem.value = null
  modalError.value = ''
  scheduleForm.value = { employee: null, floor: null, day_of_week: 1 }
  formDialog.value = true
}

function openEditDialog(sc) {
  editingItem.value = sc
  modalError.value = ''
  scheduleForm.value = {
    employee: sc.employee,
    floor: sc.floor,
    day_of_week: sc.day_of_week,
  }
  formDialog.value = true
}

async function saveSchedule() {
  modalError.value = ''
  errorMsg.value = ''
  saving.value = true
  try {
    if (editingItem.value) {
      await api.patch(`/api/schedules/${editingItem.value.schedule_id}/`, scheduleForm.value)
    } else {
      await api.post('/api/schedules/', scheduleForm.value)
    }
    formDialog.value = false
    await loadData()
  } catch (err) {
    modalError.value = formatScheduleError(err)
  } finally {
    saving.value = false
  }
}

async function deleteSchedule(sc) {
  if (!confirm(`Удалить смену (${sc.day_name}, Этаж ${sc.floor_number})?`)) return
  errorMsg.value = ''
  try {
    await api.delete(`/api/schedules/${sc.schedule_id}/`)
    await loadData()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

onMounted(loadData)
</script>