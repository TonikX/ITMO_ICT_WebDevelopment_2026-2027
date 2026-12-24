<script setup>
import { ref, onMounted } from 'vue'
import api, { extractApiError } from '../api/client'
import ConfirmDialog from '../components/ConfirmDialog.vue'

const clients = ref([])
const loading = ref(false)
const error = ref('')
const search = ref('')

// Форма клиента
const dialog = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = ref({
  passport_number: '',
  last_name: '',
  first_name: '',
  patronymic: '',
  residence: '',
})

// Карточка истории проживаний
const historyDialog = ref(false)
const selectedClient = ref(null)

// Удаление
const deleteDialog = ref(false)
const deleteLoading = ref(false)
const deleteTarget = ref(null)

const headers = [
  { title: 'ФИО', key: 'full_name' },
  { title: 'Паспорт', key: 'passport_number' },
  { title: 'Место жительства', key: 'residence' },
  { title: 'Проживаний', key: 'stays_count' },
  { title: 'Действия', key: 'actions', sortable: false, align: 'end' },
]

function formatName(c) {
  return [c.last_name, c.first_name, c.patronymic].filter(Boolean).join(' ')
}

async function loadClients() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/api/clients/with-stays/')
    clients.value = data.map((c) => ({
      ...c,
      full_name: formatName(c),
      stays_count: c.stays?.length || 0,
    }))
  } catch (err) {
    error.value = extractApiError(err, 'Не удалось загрузить список клиентов.')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingId.value = null
  formError.value = ''
  form.value = { passport_number: '', last_name: '', first_name: '', patronymic: '', residence: '' }
  dialog.value = true
}

function openEdit(item) {
  editingId.value = item.id
  formError.value = ''
  form.value = {
    passport_number: item.passport_number,
    last_name: item.last_name,
    first_name: item.first_name,
    patronymic: item.patronymic || '',
    residence: item.residence,
  }
  dialog.value = true
}

async function saveClient() {
  formError.value = ''
  saving.value = true
  try {
    const payload = {
      passport_number: form.value.passport_number.trim(),
      last_name: form.value.last_name.trim(),
      first_name: form.value.first_name.trim(),
      patronymic: form.value.patronymic.trim(),
      residence: form.value.residence.trim(),
    }
    if (editingId.value) {
      await api.patch(`/api/clients/${editingId.value}/`, payload)
    } else {
      await api.post('/api/clients/', payload)
    }
    dialog.value = false
    await loadClients()
  } catch (err) {
    formError.value = extractApiError(err, 'Не удалось сохранить клиента.')
  } finally {
    saving.value = false
  }
}

function openHistory(item) {
  selectedClient.value = item
  historyDialog.value = true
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
    await api.delete(`/api/clients/${deleteTarget.value.id}/`)
    deleteDialog.value = false
    await loadClients()
  } catch (err) {
    deleteDialog.value = false
    error.value = extractApiError(err, 'Нельзя удалить клиента: вероятно, у него есть история проживаний.')
  } finally {
    deleteLoading.value = false
  }
}

onMounted(loadClients)
</script>

<template>
  <div>
    <div class="d-flex flex-wrap align-center justify-space-between ga-3 mb-4">
      <h1 class="text-h5 font-weight-bold">Клиенты</h1>
      <v-btn color="primary" prepend-icon="mdi-account-plus" @click="openCreate">
        Добавить клиента
      </v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal" closable class="mb-4" @click:close="error = ''">
      {{ error }}
    </v-alert>

    <v-card elevation="1" class="pa-4">
      <v-text-field
        v-model="search"
        label="Поиск по фамилии, паспорту или городу"
        prepend-inner-icon="mdi-magnify"
        variant="outlined"
        density="compact"
        clearable
        class="mb-3"
      />

      <v-data-table :headers="headers" :items="clients" :search="search" :loading="loading" density="comfortable">
        <template #item.stays_count="{ item }">
          <v-btn size="small" variant="tonal" color="primary" @click="openHistory(item)">
            История ({{ item.stays_count }})
          </v-btn>
        </template>
        <template #item.actions="{ item }">
          <v-btn icon="mdi-pencil" size="small" variant="text" @click="openEdit(item)" />
          <v-btn icon="mdi-delete" size="small" variant="text" color="error" @click="askDelete(item)" />
        </template>
      </v-data-table>
    </v-card>

    <!-- Диалог создания/редактирования -->
    <v-dialog v-model="dialog" max-width="500">
      <v-card class="pa-4">
        <v-card-title>{{ editingId ? 'Редактировать клиента' : 'Новый клиент' }}</v-card-title>
        <v-card-text>
          <v-alert v-if="formError" type="error" variant="tonal" density="compact" class="mb-3">
            {{ formError }}
          </v-alert>
          <v-text-field v-model="form.last_name" label="Фамилия" variant="outlined" density="compact" class="mb-2" />
          <v-text-field v-model="form.first_name" label="Имя" variant="outlined" density="compact" class="mb-2" />
          <v-text-field v-model="form.patronymic" label="Отчество" variant="outlined" density="compact" class="mb-2" />
          <v-text-field v-model="form.passport_number" label="Номер паспорта" variant="outlined" density="compact" class="mb-2" />
          <v-text-field v-model="form.residence" label="Постоянное место жительства (город)" variant="outlined" density="compact" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" variant="flat" :loading="saving" @click="saveClient">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Карточка истории проживаний (M:M) -->
    <v-dialog v-model="historyDialog" max-width="760">
      <v-card v-if="selectedClient" class="pa-4">
        <v-card-title>{{ selectedClient.full_name }}</v-card-title>
        <v-card-subtitle class="mb-3">
          Паспорт: {{ selectedClient.passport_number }} · Место жительства: {{ selectedClient.residence }}
        </v-card-subtitle>
        <v-card-text>
          <v-table v-if="selectedClient.stays?.length" density="compact">
            <thead>
              <tr>
                <th>Номер</th>
                <th>Этаж</th>
                <th>Заезд</th>
                <th>Выезд</th>
                <th>Город прибытия</th>
                <th>Тариф / сутки</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in selectedClient.stays" :key="s.id">
                <td>{{ s.room?.room_number }}</td>
                <td>{{ s.room?.floor_number }}</td>
                <td>{{ s.check_in_date }}</td>
                <td>
                  <v-chip v-if="!s.check_out_date" size="x-small" color="success" variant="tonal">
                    Проживает
                  </v-chip>
                  <span v-else>{{ s.check_out_date }}</span>
                </td>
                <td>{{ s.arrival_city }}</td>
                <td>{{ s.price_per_day }} ₽</td>
              </tr>
            </tbody>
          </v-table>
          <div v-else class="text-body-2 text-medium-emphasis">У клиента пока нет записей о проживаниях.</div>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn color="primary" variant="text" @click="historyDialog = false">Закрыть</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmDialog
      v-model="deleteDialog"
      title="Удалить клиента"
      :message="`Удалить клиента ${deleteTarget?.full_name || ''}?`"
      :loading="deleteLoading"
      @confirm="confirmDelete"
    />
  </div>
</template>