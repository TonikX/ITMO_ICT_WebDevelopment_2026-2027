<template>
  <div>
    <div class="kasumori-brand-sub mb-1">KASUMORI • FOREST RESIDENCE</div>
    <h1 class="kasumori-page-title">Справочники гостиницы</h1>
    <hr class="kasumori-divider" />

    <v-alert v-if="errorMsg" variant="flat" class="kasumori-alert-error mb-4" closable @click:close="errorMsg = ''">
      {{ errorMsg }}
    </v-alert>
    <v-alert v-if="successMsg" color="success" variant="tonal" class="mb-4" closable @click:close="successMsg = ''">
      {{ successMsg }}
    </v-alert>

    <v-card class="kasumori-card pa-4">
      <v-tabs v-model="activeTab" color="#3A4D39" class="mb-4">
        <v-tab value="floors">Этажи</v-tab>
        <v-tab value="roomTypes">Типы номеров</v-tab>
        <v-tab value="countries">Страны</v-tab>
        <v-tab value="cities">Города</v-tab>
        <v-tab value="docTypes">Типы документов</v-tab>
      </v-tabs>

      <v-window v-model="activeTab">
        <v-window-item value="floors">
          <v-form @submit.prevent="addFloor" class="d-flex flex-wrap ga-3 align-end mb-5">
            <div style="width: 220px;">
              <label class="kasumori-label">Номер этажа</label>
              <v-text-field
                v-model.number="newFloor.floor_number"
                type="number"
                min="1"
                placeholder="Например, 1"
                variant="outlined"
                density="compact"
                single-line
                hide-details
                class="kasumori-input"
              />
            </div>
            <v-btn type="submit" height="40" class="kasumori-btn" :disabled="!newFloor.floor_number">
              Добавить этаж
            </v-btn>
          </v-form>

          <v-table class="kasumori-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Номер этажа</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="f in floors" :key="f.floor_id">
                <td>{{ f.floor_id }}</td>
                <td><strong>Этаж {{ f.floor_number }}</strong></td>
              </tr>
              <tr v-if="!floors.length">
                <td colspan="2" class="text-center py-4" style="color: #99948D;">Нет данных</td>
              </tr>
            </tbody>
          </v-table>
        </v-window-item>

        <v-window-item value="roomTypes">
          <v-form @submit.prevent="addRoomType" class="mb-5">
            <v-row align="end">
              <v-col cols="12" sm="4">
                <label class="kasumori-label">Название типа</label>
                <v-text-field
                  v-model="newRoomType.type_name"
                  placeholder="Одноместный"
                  variant="outlined"
                  density="compact"
                  single-line
                  hide-details
                  class="kasumori-input"
                />
              </v-col>
              <v-col cols="12" sm="3">
                <label class="kasumori-label">Вместимость (чел.)</label>
                <v-text-field
                  v-model.number="newRoomType.capacity"
                  type="number"
                  min="1"
                  max="10"
                  placeholder="1"
                  variant="outlined"
                  density="compact"
                  single-line
                  hide-details
                  class="kasumori-input"
                />
              </v-col>
              <v-col cols="12" sm="3">
                <label class="kasumori-label">Цена в сутки (₽)</label>
                <v-text-field
                  v-model.number="newRoomType.price_per_day"
                  type="number"
                  min="0"
                  step="0.01"
                  placeholder="3500"
                  variant="outlined"
                  density="compact"
                  single-line
                  hide-details
                  class="kasumori-input"
                />
              </v-col>
              <v-col cols="12" sm="2">
                <v-btn
                  type="submit"
                  height="40"
                  block
                  class="kasumori-btn"
                  :disabled="!newRoomType.type_name || !newRoomType.capacity || newRoomType.price_per_day === '' || newRoomType.price_per_day === null"
                >
                  Добавить
                </v-btn>
              </v-col>
            </v-row>
          </v-form>

          <v-table class="kasumori-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Тип номера</th>
                <th>Вместимость</th>
                <th>Стоимость / сутки</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="rt in roomTypes" :key="rt.type_id">
                <td>{{ rt.type_id }}</td>
                <td><strong>{{ rt.type_name }}</strong></td>
                <td>{{ rt.capacity }} чел.</td>
                <td style="color: #3A4D39; font-weight: 700; white-space: nowrap;">
                  {{ Number(rt.price_per_day).toLocaleString('ru-RU') }} ₽
                </td>
              </tr>
              <tr v-if="!roomTypes.length">
                <td colspan="4" class="text-center py-4" style="color: #99948D;">Нет данных</td>
              </tr>
            </tbody>
          </v-table>
        </v-window-item>

        <v-window-item value="countries">
          <v-form @submit.prevent="addCountry" class="mb-5">
            <v-row align="end">
              <v-col cols="12" sm="3">
                <label class="kasumori-label">Код ISO (2 буквы)</label>
                <v-text-field
                  v-model="newCountry.iso_code"
                  maxlength="2"
                  placeholder="RU"
                  variant="outlined"
                  density="compact"
                  single-line
                  hide-details
                  class="kasumori-input"
                />
              </v-col>
              <v-col cols="12" sm="6">
                <label class="kasumori-label">Название страны</label>
                <v-text-field
                  v-model="newCountry.country_name"
                  placeholder="Россия"
                  variant="outlined"
                  density="compact"
                  single-line
                  hide-details
                  class="kasumori-input"
                />
              </v-col>
              <v-col cols="12" sm="3">
                <v-btn
                  type="submit"
                  height="40"
                  block
                  class="kasumori-btn"
                  :disabled="!newCountry.iso_code || !newCountry.country_name"
                >
                  Добавить страну
                </v-btn>
              </v-col>
            </v-row>
          </v-form>

          <v-table class="kasumori-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>ISO</th>
                <th>Страна</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="c in countries" :key="c.country_id">
                <td>{{ c.country_id }}</td>
                <td><span class="ks-badge ks-badge-muted">{{ c.iso_code }}</span></td>
                <td><strong>{{ c.country_name }}</strong></td>
              </tr>
              <tr v-if="!countries.length">
                <td colspan="3" class="text-center py-4" style="color: #99948D;">Нет данных</td>
              </tr>
            </tbody>
          </v-table>
        </v-window-item>

        <v-window-item value="cities">
          <v-form @submit.prevent="addCity" class="mb-5">
            <v-row align="end">
              <v-col cols="12" sm="5">
                <label class="kasumori-label">Название города</label>
                <v-text-field
                  v-model="newCity.city_name"
                  placeholder="Санкт-Петербург"
                  variant="outlined"
                  density="compact"
                  single-line
                  hide-details
                  class="kasumori-input"
                />
              </v-col>
              <v-col cols="12" sm="4">
                <label class="kasumori-label">Страна</label>
                <v-select
                  v-model="newCity.country"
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
              <v-col cols="12" sm="3">
                <v-btn
                  type="submit"
                  height="40"
                  block
                  class="kasumori-btn"
                  :disabled="!newCity.city_name || !newCity.country"
                >
                  Добавить город
                </v-btn>
              </v-col>
            </v-row>
          </v-form>

          <v-table class="kasumori-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Город</th>
                <th>Страна</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="ct in cities" :key="ct.city_id">
                <td>{{ ct.city_id }}</td>
                <td><strong>{{ ct.city_name }}</strong></td>
                <td>{{ ct.country_name }}</td>
              </tr>
              <tr v-if="!cities.length">
                <td colspan="3" class="text-center py-4" style="color: #99948D;">Нет данных</td>
              </tr>
            </tbody>
          </v-table>
        </v-window-item>

        <v-window-item value="docTypes">
          <v-form @submit.prevent="addDocType" class="d-flex flex-wrap ga-3 align-end mb-5">
            <div style="width: 300px;">
              <label class="kasumori-label">Название документа</label>
              <v-text-field
                v-model="newDocType.type_name"
                placeholder="Паспорт РФ"
                variant="outlined"
                density="compact"
                single-line
                hide-details
                class="kasumori-input"
              />
            </div>
            <v-btn type="submit" height="40" class="kasumori-btn" :disabled="!newDocType.type_name">
              Добавить документ
            </v-btn>
          </v-form>

          <v-table class="kasumori-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Название документа</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="dt in docTypes" :key="dt.doc_type_id">
                <td>{{ dt.doc_type_id }}</td>
                <td><strong>{{ dt.type_name }}</strong></td>
              </tr>
              <tr v-if="!docTypes.length">
                <td colspan="2" class="text-center py-4" style="color: #99948D;">Нет данных</td>
              </tr>
            </tbody>
          </v-table>
        </v-window-item>
      </v-window>
    </v-card>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import api, { formatApiError } from '@/services/api'

const activeTab = ref('floors')
const errorMsg = ref('')
const successMsg = ref('')

const floors = ref([])
const roomTypes = ref([])
const countries = ref([])
const cities = ref([])
const docTypes = ref([])

const newFloor = ref({ floor_number: '' })
const newRoomType = ref({ type_name: '', capacity: 1, price_per_day: '' })
const newCountry = ref({ iso_code: '', country_name: '' })
const newCity = ref({ city_name: '', country: null })
const newDocType = ref({ type_name: '' })

watch(activeTab, () => {
  errorMsg.value = ''
  successMsg.value = ''
})

function formatReferenceError(err) {
  const data = err?.response?.data
  if (!data || typeof data !== 'object') return formatApiError(err)

  if (data.floor_number) {
    const t = String(data.floor_number).toLowerCase()
    if (t.includes('уже существует') || t.includes('already exists')) {
      return 'Этаж с таким номером уже существует.'
    }
    return 'Проверьте корректность номера этажа.'
  }
  if (data.iso_code) {
    const t = String(data.iso_code).toLowerCase()
    if (t.includes('уже существует') || t.includes('already exists')) {
      return 'Страна с таким кодом ISO уже добавлена.'
    }
    return 'Код ISO должен состоять не более чем из 2 символов.'
  }
  if (data.country_name) {
    const t = String(data.country_name).toLowerCase()
    if (t.includes('уже существует') || t.includes('already exists')) {
      return 'Страна с таким названием уже существует.'
    }
    return 'Проверьте название страны.'
  }
  if (data.type_name) {
    const t = String(data.type_name).toLowerCase()
    if (t.includes('уже существует') || t.includes('already exists')) {
      return 'Запись с таким названием уже существует.'
    }
    return 'Проверьте название типа.'
  }
  if (data.capacity) {
    return 'Укажите корректную вместимость (положительное число).'
  }
  if (data.price_per_day) {
    return 'Укажите корректную стоимость проживания в сутки.'
  }
  if (data.city_name) {
    return 'Проверьте название города.'
  }
  if (data.country) {
    return 'Выберите страну из списка.'
  }

  return formatApiError(err)
}

async function loadAll() {
  try {
    const [fRes, rtRes, cRes, ctRes, dtRes] = await Promise.all([
      api.get('/api/floors/'),
      api.get('/api/room-types/'),
      api.get('/api/countries/'),
      api.get('/api/cities/'),
      api.get('/api/document-types/'),
    ])
    floors.value = fRes.data
    roomTypes.value = rtRes.data
    countries.value = cRes.data
    cities.value = ctRes.data
    docTypes.value = dtRes.data
  } catch (err) {
    errorMsg.value = formatApiError(err)
  }
}

async function addFloor() {
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.post('/api/floors/', newFloor.value)
    newFloor.value = { floor_number: '' }
    successMsg.value = 'Этаж добавлен'
    await loadAll()
  } catch (err) {
    errorMsg.value = formatReferenceError(err)
  }
}

async function addRoomType() {
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.post('/api/room-types/', newRoomType.value)
    newRoomType.value = { type_name: '', capacity: 1, price_per_day: '' }
    successMsg.value = 'Тип номера добавлен'
    await loadAll()
  } catch (err) {
    errorMsg.value = formatReferenceError(err)
  }
}

async function addCountry() {
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.post('/api/countries/', {
      iso_code: newCountry.value.iso_code.toUpperCase(),
      country_name: newCountry.value.country_name,
    })
    newCountry.value = { iso_code: '', country_name: '' }
    successMsg.value = 'Страна добавлена'
    await loadAll()
  } catch (err) {
    errorMsg.value = formatReferenceError(err)
  }
}

async function addCity() {
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.post('/api/cities/', newCity.value)
    newCity.value = { city_name: '', country: null }
    successMsg.value = 'Город добавлен'
    await loadAll()
  } catch (err) {
    errorMsg.value = formatReferenceError(err)
  }
}

async function addDocType() {
  errorMsg.value = ''
  successMsg.value = ''
  try {
    await api.post('/api/document-types/', newDocType.value)
    newDocType.value = { type_name: '' }
    successMsg.value = 'Тип документа добавлен'
    await loadAll()
  } catch (err) {
    errorMsg.value = formatReferenceError(err)
  }
}

onMounted(loadAll)
</script>