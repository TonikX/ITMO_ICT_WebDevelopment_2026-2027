<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { extractApiError } from '../api/client'

const tab = ref('quarterly')
const rooms = ref([])
const clients = ref([])

const currentYear = new Date().getFullYear()
const currentQuarter = Math.floor(new Date().getMonth() / 3) + 1

// 1. Квартальный отчёт
const qForm = ref({ quarter: currentQuarter, year: currentYear })
const qLoading = ref(false)
const qError = ref('')
const qResult = ref(null)

// 2. Клиенты номера за период
const roomForm = ref({ room_id: null, start_date: `${currentYear}-01-01`, end_date: `${currentYear}-12-31` })
const roomLoading = ref(false)
const roomError = ref('')
const roomResult = ref(null)

// 3. Прибывшие из города
const cityForm = ref({ city: '' })
const cityLoading = ref(false)
const cityError = ref('')
const cityResult = ref(null)

// 4. Проживавшие в те же дни
const sameForm = ref({ client_id: null, start_date: `${currentYear}-01-01`, end_date: `${currentYear}-12-31` })
const sameLoading = ref(false)
const sameError = ref('')
const sameResult = ref(null)

const roomOptions = computed(() =>
  rooms.value.map((r) => ({ id: r.id, title: `№ ${r.room_number} (этаж ${r.floor_number}, ${r.room_type_name})` }))
)

const clientOptions = computed(() =>
  clients.value.map((c) => ({
    id: c.id,
    title: `${c.last_name} ${c.first_name}${c.patronymic ? ' ' + c.patronymic : ''} (${c.passport_number})`,
  }))
)

async function loadDirectories() {
  try {
    const [roomsRes, clientsRes] = await Promise.all([api.get('/api/rooms/'), api.get('/api/clients/')])
    rooms.value = roomsRes.data
    clients.value = clientsRes.data
    if (rooms.value.length) roomForm.value.room_id = rooms.value[0].id
    if (clients.value.length) sameForm.value.client_id = clients.value[0].id
  } catch {
    // ошибки покажутся при выполнении конкретных запросов
  }
}

async function runQuarterly() {
  qError.value = ''
  qResult.value = null
  qLoading.value = true
  try {
    const { data } = await api.get('/api/analytics/quarterly-report/', {
      params: { quarter: qForm.value.quarter, year: qForm.value.year },
    })
    qResult.value = data
  } catch (err) {
    qError.value = extractApiError(err, 'Не удалось сформировать квартальный отчёт.')
  } finally {
    qLoading.value = false
  }
}

async function runRoomClients() {
  roomError.value = ''
  roomResult.value = null
  roomLoading.value = true
  try {
    const { data } = await api.get('/api/analytics/room-clients/', {
      params: {
        room_id: roomForm.value.room_id,
        start_date: roomForm.value.start_date,
        end_date: roomForm.value.end_date,
      },
    })
    roomResult.value = data
  } catch (err) {
    roomError.value = extractApiError(err, 'Не удалось получить клиентов номера.')
  } finally {
    roomLoading.value = false
  }
}

async function runByCity() {
  cityError.value = ''
  cityResult.value = null
  cityLoading.value = true
  try {
    const { data } = await api.get('/api/analytics/clients-by-city/', {
      params: { city: cityForm.value.city.trim() },
    })
    cityResult.value = data
  } catch (err) {
    cityError.value = extractApiError(err, 'Не удалось выполнить поиск по городу.')
  } finally {
    cityLoading.value = false
  }
}

async function runSamePeriod() {
  sameError.value = ''
  sameResult.value = null
  sameLoading.value = true
  try {
    const { data } = await api.get('/api/analytics/same-period-clients/', {
      params: {
        client_id: sameForm.value.client_id,
        start_date: sameForm.value.start_date,
        end_date: sameForm.value.end_date,
      },
    })
    sameResult.value = data
  } catch (err) {
    sameError.value = extractApiError(err, 'Не удалось получить список проживавших в те же дни.')
  } finally {
    sameLoading.value = false
  }
}

onMounted(async () => {
  await loadDirectories()
  await runQuarterly()
})
</script>

<template>
  <div>
    <h1 class="text-h5 font-weight-bold mb-4">Аналитика и квартальный отчёт</h1>

    <v-card elevation="1">
      <v-tabs v-model="tab" color="primary" show-arrows>
        <v-tab value="quarterly" prepend-icon="mdi-file-chart">Квартальный отчёт</v-tab>
        <v-tab value="room-clients" prepend-icon="mdi-bed">Клиенты номера</v-tab>
        <v-tab value="by-city" prepend-icon="mdi-city">Прибывшие из города</v-tab>
        <v-tab value="same-period" prepend-icon="mdi-account-multiple-check">Проживавшие в те же дни</v-tab>
      </v-tabs>
      <v-divider />

      <v-window v-model="tab">
        <!-- Квартальный отчёт -->
        <v-window-item value="quarterly" class="pa-5">
          <v-row align="center" class="mb-2">
            <v-col cols="12" sm="4" md="3">
              <v-select
                v-model="qForm.quarter"
                :items="[
                  { title: '1 квартал (Янв–Мар)', value: 1 },
                  { title: '2 квартал (Апр–Июн)', value: 2 },
                  { title: '3 квартал (Июл–Сен)', value: 3 },
                  { title: '4 квартал (Окт–Дек)', value: 4 },
                ]"
                label="Квартал"
                variant="outlined"
                density="compact"
                hide-details
              />
            </v-col>
            <v-col cols="12" sm="4" md="2">
              <v-text-field
                v-model.number="qForm.year"
                label="Год"
                type="number"
                variant="outlined"
                density="compact"
                hide-details
              />
            </v-col>
            <v-col cols="12" sm="4" md="3">
              <v-btn color="primary" :loading="qLoading" @click="runQuarterly">Сформировать отчёт</v-btn>
            </v-col>
          </v-row>

          <v-alert v-if="qError" type="error" variant="tonal" density="compact" class="my-3">{{ qError }}</v-alert>

          <template v-if="qResult">
            <v-row class="my-3">
              <v-col cols="12" md="6">
                <v-card variant="tonal" color="primary" class="pa-4">
                  <div class="text-body-2">Период отчёта</div>
                  <div class="text-h6 font-weight-bold">
                    {{ qResult.period.start_date }} — {{ qResult.period.end_date }}
                  </div>
                </v-card>
              </v-col>
              <v-col cols="12" md="6">
                <v-card variant="tonal" color="success" class="pa-4">
                  <div class="text-body-2">Общий доход гостиницы за квартал</div>
                  <div class="text-h5 font-weight-bold">{{ qResult.total_hotel_income }} ₽</div>
                </v-card>
              </v-col>
            </v-row>

            <div class="text-subtitle-2 font-weight-bold mt-4 mb-2">Количество номеров по этажам</div>
            <div class="d-flex flex-wrap ga-2 mb-4">
              <v-chip v-for="fl in qResult.rooms_per_floor" :key="fl.number" color="secondary" variant="tonal">
                Этаж {{ fl.number }}: {{ fl.rooms_count }} ном.
              </v-chip>
            </div>

            <div class="text-subtitle-2 font-weight-bold mb-2">Детализация по номерам</div>
            <v-table density="compact">
              <thead>
                <tr>
                  <th>Номер</th>
                  <th>Этаж</th>
                  <th>Тип</th>
                  <th>Уникальных клиентов</th>
                  <th class="text-right">Доход за квартал</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="row in qResult.rooms_report" :key="row.room_id">
                  <td>{{ row.room_number }}</td>
                  <td>{{ row.floor }}</td>
                  <td>{{ row.room_type }}</td>
                  <td>{{ row.clients_count }}</td>
                  <td class="text-right font-weight-medium">{{ row.income }} ₽</td>
                </tr>
              </tbody>
            </v-table>
          </template>
        </v-window-item>

        <!-- Клиенты номера за период -->
        <v-window-item value="room-clients" class="pa-5">
          <v-row align="center">
            <v-col cols="12" md="4">
              <v-select
                v-model="roomForm.room_id"
                :items="roomOptions"
                item-title="title"
                item-value="id"
                label="Номер комнаты"
                variant="outlined"
                density="compact"
                hide-details
              />
            </v-col>
            <v-col cols="12" sm="6" md="3">
              <v-text-field v-model="roomForm.start_date" label="Начало периода" type="date" variant="outlined" density="compact" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="3">
              <v-text-field v-model="roomForm.end_date" label="Конец периода" type="date" variant="outlined" density="compact" hide-details />
            </v-col>
            <v-col cols="12" md="2">
              <v-btn color="primary" block :loading="roomLoading" @click="runRoomClients">Показать</v-btn>
            </v-col>
          </v-row>

          <v-alert v-if="roomError" type="error" variant="tonal" density="compact" class="mt-4">{{ roomError }}</v-alert>

          <div v-if="roomResult" class="mt-4">
            <div class="text-subtitle-2 mb-2">
              Номер {{ roomResult.room.room_number }} ({{ roomResult.period.start_date }} — {{ roomResult.period.end_date }}):
              найдено клиентов — <strong>{{ roomResult.clients_count }}</strong>
            </div>
            <v-table v-if="roomResult.clients.length" density="compact">
              <thead>
                <tr>
                  <th>ФИО</th>
                  <th>Паспорт</th>
                  <th>Место жительства</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="c in roomResult.clients" :key="c.id">
                  <td>{{ c.last_name }} {{ c.first_name }} {{ c.patronymic }}</td>
                  <td>{{ c.passport_number }}</td>
                  <td>{{ c.residence }}</td>
                </tr>
              </tbody>
            </v-table>
            <div v-else class="text-body-2 text-medium-emphasis">За указанный период в этом номере никто не проживал.</div>
          </div>
        </v-window-item>

        <!-- Прибывшие из заданного города -->
        <v-window-item value="by-city" class="pa-5">
          <v-row align="center">
            <v-col cols="12" sm="8" md="5">
              <v-text-field
                v-model="cityForm.city"
                label="Город прибытия (например, Москва)"
                variant="outlined"
                density="compact"
                hide-details
                @keyup.enter="runByCity"
              />
            </v-col>
            <v-col cols="12" sm="4" md="3">
              <v-btn color="primary" :loading="cityLoading" @click="runByCity">Найти</v-btn>
            </v-col>
          </v-row>

          <v-alert v-if="cityError" type="error" variant="tonal" density="compact" class="mt-4">{{ cityError }}</v-alert>

          <div v-if="cityResult" class="mt-4">
            <div class="text-subtitle-2 mb-2">
              Прибыли из города <strong>{{ cityResult.arrival_city }}</strong>:
              найдено клиентов — <strong>{{ cityResult.clients_count }}</strong>
            </div>
            <v-table v-if="cityResult.clients.length" density="compact">
              <thead>
                <tr>
                  <th>ФИО</th>
                  <th>Паспорт</th>
                  <th>Постоянное место жительства</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="c in cityResult.clients" :key="c.id">
                  <td>{{ c.last_name }} {{ c.first_name }} {{ c.patronymic }}</td>
                  <td>{{ c.passport_number }}</td>
                  <td>{{ c.residence }}</td>
                </tr>
              </tbody>
            </v-table>
            <div v-else class="text-body-2 text-medium-emphasis">Клиентов, прибывших из этого города, не найдено.</div>
          </div>
        </v-window-item>

        <!-- Проживавшие в те же дни -->
        <v-window-item value="same-period" class="pa-5">
          <v-row align="center">
            <v-col cols="12" md="4">
              <v-select
                v-model="sameForm.client_id"
                :items="clientOptions"
                item-title="title"
                item-value="id"
                label="Целевой клиент"
                variant="outlined"
                density="compact"
                hide-details
              />
            </v-col>
            <v-col cols="12" sm="6" md="3">
              <v-text-field v-model="sameForm.start_date" label="Начало периода" type="date" variant="outlined" density="compact" hide-details />
            </v-col>
            <v-col cols="12" sm="6" md="3">
              <v-text-field v-model="sameForm.end_date" label="Конец периода" type="date" variant="outlined" density="compact" hide-details />
            </v-col>
            <v-col cols="12" md="2">
              <v-btn color="primary" block :loading="sameLoading" @click="runSamePeriod">Показать</v-btn>
            </v-col>
          </v-row>

          <v-alert v-if="sameError" type="error" variant="tonal" density="compact" class="mt-4">{{ sameError }}</v-alert>

          <div v-if="sameResult" class="mt-4">
            <div class="text-subtitle-2 mb-2">
              Проживали в те же дни, что и
              <strong>{{ sameResult.target_client.last_name }} {{ sameResult.target_client.first_name }}</strong>
              ({{ sameResult.period.start_date }} — {{ sameResult.period.end_date }}):
              <strong>{{ sameResult.clients_count }}</strong>
            </div>
            <v-table v-if="sameResult.clients.length" density="compact">
              <thead>
                <tr>
                  <th>ФИО</th>
                  <th>Паспорт</th>
                  <th>Место жительства</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="c in sameResult.clients" :key="c.id">
                  <td>{{ c.last_name }} {{ c.first_name }} {{ c.patronymic }}</td>
                  <td>{{ c.passport_number }}</td>
                  <td>{{ c.residence }}</td>
                </tr>
              </tbody>
            </v-table>
            <div v-else class="text-body-2 text-medium-emphasis">Пересекающихся проживаний с другими клиентами не найдено.</div>
          </div>
        </v-window-item>
      </v-window>
    </v-card>
  </div>
</template>