<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { extractApiError } from '../api/client'
import ConfirmDialog from '../components/ConfirmDialog.vue'

const staffList = ref([])
const loading = ref(false)
const error = ref('')
const infoMessage = ref('')
const statusFilter = ref('active') // active | dismissed | all

// Форма приёма/редактирования
const dialog = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = ref({
  last_name: '',
  first_name: '',
  patronymic: '',
  hire_date: '',
  dismissal_date: '',
  is_active: true,
})

// Диалог увольнения
const dismissDialog = ref(false)
const dismissSaving = ref(false)
const dismissError = ref('')
const dismissTarget = ref(null)
const dismissDate = ref('')

// Удаление
const deleteDialog = ref(false)
const deleteLoading = ref(false)
const deleteTarget = ref(null)

const headers = [
  { title: 'ФИО', key: 'full_name' },
  { title: 'Дата приёма', key: 'hire_date' },
  { title: 'Дата увольнения', key: 'dismissal_date' },
  { title: 'Статус', key: 'is_active' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

function todayISO() {
  const d = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

const filteredStaff = computed(() => {
  if (statusFilter.value === 'active') return staffList.value.filter((s) => s.is_active)
  if (statusFilter.value === 'dismissed') return staffList.value.filter((s) => !s.is_active)
  return staffList.value
})

async function loadStaff() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/api/staff/')
    staffList.value = data.map((s) => ({
      ...s,
      full_name: [s.last_name, s.first_name, s.patronymic].filter(Boolean).join(' '),
    }))
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить список сотрудников.')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  formError.value = ''
  form.value = {
    last_name: '',
    first_name: '',
    patronymic: '',
    hire_date: todayISO(),
    dismissal_date: '',
    is_active: true,
  }
  dialog.value = true
}

function openEdit(item) {
  editingId.value = item.id
  formError.value = ''
  form.value = {
    last_name: item.last_name,
    first_name: item.first_name,
    patronymic: item.patronymic || '',
    hire_date: item.hire_date,
    dismissal_date: item.dismissal_date || '',
    is_active: item.is_active,
  }
  dialog.value = true
}

async function saveStaff() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      last_name: form.value.last_name.trim(),
      first_name: form.value.first_name.trim(),
      patronymic: form.value.patronymic.trim(),
      hire_date: form.value.hire_date,
      dismissal_date: form.value.dismissal_date || null,
      is_active: form.value.is_active,
    }
    if (editingId.value) {
      await api.patch(`/api/staff/${editingId.value}/`, payload)
    } else {
      await api.post('/api/staff/', payload)
    }
    dialog.value = false
    await loadStaff()
  } catch (err) {
    formError.value = extractApiError(err, 'Не удалось сохранить данные сотрудника.')
  } finally {
    saving.value = false
  }
}

function openDismiss(item) {
  dismissTarget.value = item
  dismissDate.value = todayISO()
  dismissError.value = ''
  dismissDialog.value = true
}

async function submitDismiss() {
  if (!dismissTarget.value) return
  dismissError.value = ''
  dismissSaving.value = true
  try {
    const { data } = await api.post(`/api/staff/${dismissTarget.value.id}/dismiss/`, {
      dismissal_date: dismissDate.value,
    })
    dismissDialog.value = false
    infoMessage.value = `Сотрудник ${dismissTarget.value.full_name} уволен. Удалено смен из расписания: ${data.deleted_schedule_entries}.`
    await loadStaff()
  } catch (err) {
    dismissError.value = extractApiError(err, 'Не удалось оформить увольнение.')
  } finally {
    dismissSaving.value = false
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
    await api.delete(`/api/staff/${deleteTarget.value.id}/`)
    deleteDialog.value = false
    await loadStaff()
  } catch (err) {
    deleteDialog.value = false
    error.value = extractApiError(err, 'Не удалось удалить сотрудника.')
  } finally {
    deleteLoading.value = false
  }
}

onMounted(loadStaff)
</script>

<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <h1 class="text-h5 font-weight-bold">Сотрудники гостиницы</h1>
      <v-btn color="primary" prepend-icon="mdi-account-plus" @click="openCreate">
        Принять сотрудника
      </v-btn>
    </div>

    <v-alert v-if="infoMessage" type="info" variant="tonal" closable class="mb-4" @click:close="infoMessage = ''">
      {{ infoMessage }}
    </v-alert>
    <v-alert v-if="error" type="error" variant="tonal" closable class="mb-4" @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="1" class="pa-4">
      <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-3">
        <v-btn-toggle v-model="statusFilter" mandatory color="primary" density="compact" variant="outlined">
          <v-btn value="active">Работают</v-btn>
          <v-btn value="dismissed">Уволенные</v-btn>
          <v-btn value="all">Все</v-btn>
        </v-btn-toggle>
        <div class="text-body-2 text-medium-emphasis">Сотрудников: {{ filteredStaff.length }}</div>
      </div>

      <v-data-table :headers="headers" :items="filteredStaff" :loading="loading" density="comfortable">
        <template #item.dismissal_date="{ item }">
          {{ item.dismissal_date || '—' }}
        </template>
        <template #item.is_active="{ item }">
          <v-chip :color="item.is_active ? 'success' : 'grey'" size="small" variant="tonal">
            {{ item.is_active ? 'Работает' : 'Уволен' }}
          </v-chip>
        </template>
        <template #item.actions="{ item }">
          <v-btn
            v-if="item.is_active"
            size="small"
            color="error"
            variant="tonal"
            class="mr-1"
            @click="openDismiss(item)"
          >
            Уволить
          </v-btn>
          <v-btn icon="mdi-pencil" size="small" variant="text" @click="openEdit(item)" />
          <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="askDelete(item)" />
        </template>
      </v-data-table>
    </v-card>

    <!-- Диалог приёма / редактирования -->
    <v-dialog v-model="dialog" max-width="480">
      <v-card class="pa-4">
        <v-card-title>{{ editingId ? 'Редактировать сотрудника' : 'Приём сотрудника' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-text-field v-model="form.last_name" label="Фамилия" variant="outlined" density="compact" class="mb-2" />
          <v-text-field v-model="form.first_name" label="Имя" variant="outlined" density="compact" class="mb-2" />
          <v-text-field v-model="form.patronymic" label="Отчество" variant="outlined" density="compact" class="mb-2" />
          <v-text-field v-model="form.hire_date" label="Дата приёма" type="date" variant="outlined" density="compact" class="mb-2" />
          <v-text-field
            v-if="editingId"
            v-model="form.dismissal_date"
            label="Дата увольнения (если уволен)"
            type="date"
            clearable
            variant="outlined"
            density="compact"
            class="mb-2"
          />
          <v-switch v-if="editingId" v-model="form.is_active" label="Активен (работает)" color="primary" hide-details />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" variant="flat" :loading="saving" @click="saveStaff">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Диалог мягкого увольнения -->
    <v-dialog v-model="dismissDialog" max-width="440">
      <v-card class="pa-4">
        <v-card-title>Увольнение сотрудника</v-card-title>
        <v-card-text>
          <div class="text-body-2 mb-3">
            Сотрудник <strong>{{ dismissTarget?.full_name }}</strong> будет переведён в статус «Уволен»,
            а его смены в расписании уборки будут автоматически очищены.
          </div>
          <v-alert v-if="dismissError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ dismissError }}
          </v-alert>
          <v-text-field v-model="dismissDate" label="Дата увольнения" type="date" variant="outlined" density="compact" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dismissDialog = false">Отмена</v-btn>
          <v-btn color="error" variant="flat" :loading="dismissSaving" @click="submitDismiss">Уволить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmDialog
      v-model="deleteDialog"
      title="Удалить сотрудника"
      :message="`Полностью удалить запись сотрудника ${deleteTarget?.full_name || ''} из базы?`"
      :loading="deleteLoading"
      @confirm="confirmDelete"
    />
  </div>
</template>