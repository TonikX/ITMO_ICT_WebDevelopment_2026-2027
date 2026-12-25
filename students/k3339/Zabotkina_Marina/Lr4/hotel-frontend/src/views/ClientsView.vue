<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-end mb-2 ga-3">
      <div>
        <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
        <h1 class="kasumori-page-title">Клиенты гостиницы</h1>
      </div>
      <v-btn height="42" class="kasumori-btn" prepend-icon="mdi-account-plus" @click="openCreateDialog">
        Добавить клиента
      </v-btn>
    </div>
    <hr class="kasumori-divider" />

    <v-alert v-if="errorMsg" variant="flat" class="kasumori-alert-error mb-4" closable @click:close="errorMsg = ''">
      {{ errorMsg }}
    </v-alert>

    <v-card class="kasumori-card pa-4 mb-4">
      <label class="kasumori-label">Фильтр по городу прибытия</label>
      <div class="d-flex flex-wrap align-center ga-3">
        <div style="flex: 1; min-width: 240px; max-width: 420px;">
          <v-text-field
            v-model="cityQuery"
            placeholder="Например: Москва"
            variant="outlined"
            density="compact"
            single-line
            hide-details
            class="kasumori-input"
            @keyup.enter="filterByCity"
          />
        </div>
        <v-btn height="40" class="kasumori-btn" @click="filterByCity">Найти</v-btn>
        <v-btn height="40" class="kasumori-btn-outline" @click="resetCityFilter">Сбросить</v-btn>
        <span
          v-if="cityCount !== null"
          class="ks-badge ks-badge-success ml-sm-auto"
          style="height: 40px; padding: 0 16px;"
        >
          Найдено клиентов: {{ cityCount }}
        </span>
      </div>
    </v-card>

    <v-table class="kasumori-table">
      <thead>
        <tr>
          <th>ФИО</th>
          <th>Документ</th>
          <th>Дата рождения</th>
          <th>Гражданство</th>
          <th>Город прибытия</th>
          <th>Контакты</th>
          <th class="text-right">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="c in clients" :key="c.client_id">
          <td><strong>{{ c.last_name }} {{ c.first_name }} {{ c.middle_name || '' }}</strong></td>
          <td>{{ c.doc_type_name }} {{ c.doc_series || '' }} {{ c.doc_number }}</td>
          <td style="white-space: nowrap;">{{ c.birth_date }}</td>
          <td>{{ c.citizenship_name }}</td>
          <td>{{ c.city_name }}</td>
          <td>
            <div style="white-space: nowrap;">{{ c.phone || '—' }}</div>
            <div style="font-size: 11px; color: #75716B;">{{ c.email || '' }}</div>
          </td>
          <td class="text-right">
            <div class="d-inline-flex align-center justify-end ga-1" style="white-space: nowrap;">
              <v-btn size="small" variant="text" color="#3A4D39" @click="openDetailsDialog(c)">
                Справки
              </v-btn>
              <v-btn size="small" variant="text" color="#4B4843" @click="openEditDialog(c)">
                Изменить
              </v-btn>
              <v-btn size="small" variant="text" color="#C25E3E" @click="deleteClient(c)">
                Удалить
              </v-btn>
            </div>
          </td>
        </tr>
        <tr v-if="!clients.length">
          <td colspan="7" class="text-center py-6" style="color: #99948D;">Клиенты не найдены</td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="formDialog" max-width="640">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-4">
          {{ editingClient ? 'Редактирование клиента' : 'Новый клиент' }}
        </div>

        <v-alert v-if="modalError" variant="flat" class="kasumori-alert-error mb-4 text-body-2">
          {{ modalError }}
        </v-alert>

        <v-form @submit.prevent="saveClient">
          <v-row>
            <v-col cols="12" sm="4">
              <label class="kasumori-label">Фамилия</label>
              <v-text-field v-model="clientForm.last_name" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
            </v-col>
            <v-col cols="12" sm="4">
              <label class="kasumori-label">Имя</label>
              <v-text-field v-model="clientForm.first_name" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
            </v-col>
            <v-col cols="12" sm="4">
              <label class="kasumori-label">Отчество</label>
              <v-text-field v-model="clientForm.middle_name" variant="outlined" density="compact" single-line hide-details class="kasumori-input" />
            </v-col>

            <v-col cols="12" sm="4">
              <label class="kasumori-label">Тип документа</label>
              <v-select
                v-model="clientForm.doc_type"
                :items="docTypes"
                item-title="type_name"
                item-value="doc_type_id"
                placeholder="Выберите тип"
                variant="outlined"
                density="compact"
                single-line
                hide-details
                class="kasumori-input"
              />
            </v-col>
            <v-col cols="12" sm="4">
              <label class="kasumori-label">Серия</label>
              <v-text-field v-model="clientForm.doc_series" placeholder="4510" variant="outlined" density="compact" single-line hide-details class="kasumori-input" />
            </v-col>
            <v-col cols="12" sm="4">
              <label class="kasumori-label">Номер документа</label>
              <v-text-field v-model="clientForm.doc_number" placeholder="123456" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
            </v-col>

            <v-col cols="12" sm="4">
              <label class="kasumori-label">Дата рождения</label>
              <v-text-field v-model="clientForm.birth_date" type="date" variant="outlined" density="compact" single-line hide-details class="kasumori-input" required />
            </v-col>
            <v-col cols="12" sm="4">
              <label class="kasumori-label">Гражданство</label>
              <v-select
                v-model="clientForm.citizenship"
                :items="countries"
                item-title="country_name"
                item-value="country_id"
                placeholder="Выберите страну"
                variant="outlined"
                density="compact"
                single-line
                hide-details
                class="kasumori-input"
              />
            </v-col>
            <v-col cols="12" sm="4">
              <label class="kasumori-label">Город прибытия</label>
              <v-select
                v-model="clientForm.city"
                :items="cities"
                :item-title="(ct) => `${ct.city_name} (${ct.country_name})`"
                item-value="city_id"
                placeholder="Выберите город"
                variant="outlined"
                density="compact"
                single-line
                hide-details
                class="kasumori-input"
              />
            </v-col>

            <v-col cols="12" sm="6">
              <label class="kasumori-label">Телефон</label>
              <v-text-field v-model="clientForm.phone" placeholder="+79990001122" variant="outlined" density="compact" single-line hide-details class="kasumori-input" />
            </v-col>
            <v-col cols="12" sm="6">
              <label class="kasumori-label">Email</label>
              <v-text-field v-model="clientForm.email" type="email" placeholder="kate@gmail.com" variant="outlined" density="compact" single-line hide-details class="kasumori-input" />
            </v-col>
          </v-row>

          <div class="d-flex justify-end ga-2 mt-5">
            <v-btn class="kasumori-btn-outline" height="40" @click="formDialog = false">Отмена</v-btn>
            <v-btn type="submit" class="kasumori-btn" height="40" :loading="saving">Сохранить</v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>

    <v-dialog v-model="detailsDialog" max-width="720">
      <v-card class="kasumori-card pa-6">
        <div class="kasumori-section-title mb-4">
          Справки по клиенту: {{ selectedClient?.last_name }} {{ selectedClient?.first_name }}
        </div>

        <div class="mb-5">
          <div class="kasumori-label mb-2">Кто убирал номер клиента в день недели</div>
          <div class="d-flex flex-wrap ga-3 align-center mb-3">
            <div style="width: 220px;">
              <v-select
                v-model="cleanerDay"
                :items="daysList"
                item-title="title"
                item-value="value"
                variant="outlined"
                density="compact"
                single-line
                hide-details
                class="kasumori-input"
              />
            </div>
            <v-btn height="40" class="kasumori-btn" @click="checkCleaner">Узнать</v-btn>
          </div>
          <div v-if="cleanerResult" class="pa-3" style="background: #FAF8F5; border: 1px solid #EAE5DC; border-radius: 8px; font-size: 13px;">
            <template v-if="cleanerResult.cleaner">
              Номер <strong>№{{ cleanerResult.room }}</strong> (Этаж {{ cleanerResult.floor }}),
              {{ cleanerResult.day_of_week }} — убирает:
              <strong>{{ cleanerResult.cleaner.last_name }} {{ cleanerResult.cleaner.first_name }} {{ cleanerResult.cleaner.middle_name || '' }}</strong>
            </template>
            <template v-else>
              {{ cleanerResult.message || cleanerResult.error }}
            </template>
          </div>
        </div>

        <hr class="kasumori-divider" />

        <div>
          <div class="kasumori-label mb-2">Клиенты, проживавшие в те же дни (период необязателен)</div>
          <v-row align="end" class="mb-3">
            <v-col cols="12" sm="4">
              <v-text-field v-model="overlapPeriod.start_date" type="date" variant="outlined" density="compact" single-line hide-details class="kasumori-input" />
            </v-col>
            <v-col cols="12" sm="4">
              <v-text-field v-model="overlapPeriod.end_date" type="date" variant="outlined" density="compact" single-line hide-details class="kasumori-input" />
            </v-col>
            <v-col cols="12" sm="4">
              <v-btn block height="40" class="kasumori-btn" @click="loadOverlapping">Показать соседей</v-btn>
            </v-col>
          </v-row>

          <v-table class="kasumori-table mb-4">
            <thead>
              <tr>
                <th>ФИО</th>
                <th>Место жительства (Город / Страна)</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="oc in overlappingClients" :key="oc.client_id">
                <td><strong>{{ oc.last_name }} {{ oc.first_name }} {{ oc.middle_name || '' }}</strong></td>
                <td>{{ oc.city_name }}, {{ oc.citizenship_name }}</td>
              </tr>
              <tr v-if="!overlappingClients.length">
                <td colspan="2" class="text-center py-3" style="color: #99948D;">Совпадений не найдено</td>
              </tr>
            </tbody>
          </v-table>
        </div>

        <div class="text-right">
          <v-btn class="kasumori-btn-outline" height="38" @click="detailsDialog = false">Закрыть</v-btn>
        </div>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'

const clients = ref([])
const docTypes = ref([])
const countries = ref([])
const cities = ref([])
const cityQuery = ref('')
const cityCount = ref(null)
const errorMsg = ref('')
const modalError = ref('')

const formDialog = ref(false)
const editingClient = ref(null)
const saving = ref(false)
const emptyForm = () => ({
  doc_type: null,
  doc_series: '',
  doc_number: '',
  last_name: '',
  first_name: '',
  middle_name: '',
  birth_date: '',
  citizenship: null,
  city: null,
  phone: '',
  email: '',
})
const clientForm = ref(emptyForm())

const detailsDialog = ref(false)
const selectedClient = ref(null)
const cleanerDay = ref(1)
const cleanerResult = ref(null)
const overlapPeriod = ref({ start_date: '', end_date: '' })
const overlappingClients = ref([])

const daysList = [
  { value: 1, title: 'Понедельник' },
  { value: 2, title: 'Вторник' },
  { value: 3, title: 'Среда' },
  { value: 4, title: 'Четверг' },
  { value: 5, title: 'Пятница' },
  { value: 6, title: 'Суббота' },
  { value: 7, title: 'Воскресенье' },
]

function formatClientError(err) {
  const data = err?.response?.data
  if (!data || typeof data !== 'object') return formatApiError(err)

  const labels = {
    last_name: 'Фамилия',
    first_name: 'Имя',
    middle_name: 'Отчество',
    doc_type: 'Тип документа',
    doc_series: 'Серия документа',
    doc_number: 'Номер документа',
    birth_date: 'Дата рождения',
    citizenship: 'Гражданство',
    city: 'Город прибытия',
    phone: 'Телефон',
    email: 'Email',
  }

  return Object.entries(data)
    .map(([field, messages]) => {
      const text = Array.isArray(messages) ? messages.join(', ') : String(messages)
      if (field === 'email' && text.toLowerCase().includes('правильный')) {
        return 'Некорректный адрес электронной почты.'
      }
      if (field === 'non_field_errors') return text
      const label = labels[field] || field
      return `${label}: ${text}`
    })
    .join(' ')
}

async function loadData() {
  try {
    const [clRes, dtRes, coRes, ciRes] = await Promise.all([
      api.get('/api/clients/'),
      api.get('/api/document-types/'),
      api.get('/api/countries/'),
      api.get('/api/cities/'),
    ])
    clients.value = clRes.data
    docTypes.value = dtRes.data
    countries.value = coRes.data
    cities.value = ciRes.data
    cityCount.value = null
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

async function filterByCity() {
  errorMsg.value = ''
  try {
    const res = await api.get('/api/queries/clients-by-city/', {
      params: { city: cityQuery.value },
    })
    clients.value = res.data.clients
    cityCount.value = res.data.clients_count
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

function resetCityFilter() {
  cityQuery.value = ''
  loadData()
}

function openCreateDialog() {
  editingClient.value = null
  modalError.value = ''
  clientForm.value = emptyForm()
  formDialog.value = true
}

function openEditDialog(client) {
  editingClient.value = client
  modalError.value = ''
  clientForm.value = {
    doc_type: client.doc_type,
    doc_series: client.doc_series || '',
    doc_number: client.doc_number,
    last_name: client.last_name,
    first_name: client.first_name,
    middle_name: client.middle_name || '',
    birth_date: client.birth_date,
    citizenship: client.citizenship,
    city: client.city,
    phone: client.phone || '',
    email: client.email || '',
  }
  formDialog.value = true
}

async function saveClient() {
  modalError.value = ''
  errorMsg.value = ''
  saving.value = true
  try {
    if (editingClient.value) {
      await api.patch(`/api/clients/${editingClient.value.client_id}/`, clientForm.value)
    } else {
      await api.post('/api/clients/', clientForm.value)
    }
    formDialog.value = false
    await loadData()
  } catch (err) {
    modalError.value = formatClientError(err)
  } finally {
    saving.value = false
  }
}

async function deleteClient(client) {
  if (!confirm(`Удалить клиента ${client.last_name} ${client.first_name}?`)) return
  errorMsg.value = ''
  try {
    await api.delete(`/api/clients/${client.client_id}/`)
    await loadData()
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

async function openDetailsDialog(client) {
  selectedClient.value = client
  cleanerResult.value = null
  overlapPeriod.value = { start_date: '', end_date: '' }
  overlappingClients.value = []
  detailsDialog.value = true
  await loadOverlapping()
}

async function checkCleaner() {
  if (!selectedClient.value) return
  try {
    const res = await api.get(`/api/queries/client-cleaner/${selectedClient.value.client_id}/`, {
      params: { day: cleanerDay.value },
    })
    cleanerResult.value = res.data
  } catch (err) {
    cleanerResult.value = { error: formatApiError(err) }
  }
}

async function loadOverlapping() {
  if (!selectedClient.value) return
  try {
    const params = {}
    if (overlapPeriod.value.start_date) params.start_date = overlapPeriod.value.start_date
    if (overlapPeriod.value.end_date) params.end_date = overlapPeriod.value.end_date
    const res = await api.get(`/api/queries/overlapping-clients/${selectedClient.value.client_id}/`, { params })
    overlappingClients.value = res.data
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

onMounted(loadData)
</script>