<template>
  <div>
    <div class="d-flex flex-wrap justify-space-between align-center mb-4 ga-3">
      <div>
        <h1 class="text-h5 font-weight-bold">Расписание рейсов, транзитные посадки и допуски</h1>
        <div class="text-caption text-medium-emphasis">
          Вложенная загрузка данных (1:N транзитные посадки и M2M допуски экипажей)
        </div>
      </div>
      <v-btn
        v-if="auth.isAuthenticated"
        color="primary"
        prepend-icon="mdi-plus"
        @click="openCreateDialog"
      >
        Добавить рейс
      </v-btn>
    </div>

    <v-card elevation="2" rounded="lg">
      <v-table>
        <thead>
          <tr>
            <th>Рейс</th>
            <th>Маршрут</th>
            <th>Самолёт</th>
            <th>Экипаж</th>
            <th>Вылет / Прилёт</th>
            <th>Билеты</th>
            <th>Транзит</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="fl in flights" :key="fl.id">
            <td class="font-weight-bold">{{ fl.flight_number }}</td>
            <td>
              <strong>{{ fl.route.code }}</strong><br />
              <span class="text-caption">{{ fl.route.departure_city }} → {{ fl.route.destination_city }}</span>
            </td>
            <td>
              {{ fl.aircraft.tail_number }}<br />
              <span class="text-caption">{{ fl.aircraft.aircraft_type_name }}</span>
            </td>
            <td>{{ fl.crew.name }}</td>
            <td class="text-caption">
              Вылет: {{ formatDt(fl.departure_datetime) }}<br />
              Прилёт: {{ formatDt(fl.arrival_datetime) }}
            </td>
            <td>
              <v-chip
                size="small"
                :color="fl.available_seats > 0 ? 'success' : 'error'"
                variant="tonal"
              >
                {{ fl.tickets_sold }} / {{ fl.total_seats }} (своб: {{ fl.available_seats }})
              </v-chip>
            </td>
            <td>
              <v-chip size="small" variant="outlined">
                {{ fl.transit_stops.length }} посад.
              </v-chip>
            </td>
            <td>
              <div class="d-flex ga-1">
                <v-btn
                  size="small"
                  variant="tonal"
                  color="primary"
                  icon="mdi-eye"
                  title="Посадки и допуски"
                  @click="openDetails(fl)"
                />
                <v-btn
                  v-if="auth.isAuthenticated"
                  size="small"
                  variant="tonal"
                  color="secondary"
                  icon="mdi-pencil"
                  title="Изменить билеты"
                  @click="openEditDialog(fl)"
                />
                <v-btn
                  v-if="auth.isAuthenticated"
                  size="small"
                  variant="tonal"
                  color="error"
                  icon="mdi-delete"
                  title="Удалить рейс"
                  @click="removeFlight(fl)"
                />
              </div>
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <!-- Диалог деталей рейса (транзитные посадки 1:N + допуски M2M) -->
    <v-dialog v-model="detailsDialog" max-width="820">
      <v-card v-if="activeFlight" rounded="lg" class="pa-4">
        <v-card-title class="d-flex justify-space-between align-center">
          <span>Рейс {{ activeFlight.flight_number }} ({{ activeFlight.route.code }})</span>
          <v-btn icon="mdi-close" variant="text" @click="detailsDialog = false" />
        </v-card-title>
        <v-card-text>
          <h3 class="text-subtitle-1 font-weight-bold mb-2">Транзитные посадки (1:N)</h3>
          <v-table v-if="activeFlight.transit_stops.length" density="compact" class="mb-3">
            <thead>
              <tr>
                <th>#</th>
                <th>Город посадки</th>
                <th>Прилёт</th>
                <th>Вылет</th>
                <th v-if="auth.isAuthenticated"></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="stop in activeFlight.transit_stops" :key="stop.id">
                <td>{{ stop.stop_order }}</td>
                <td>{{ stop.city }}</td>
                <td>{{ formatDt(stop.arrival_datetime) }}</td>
                <td>{{ formatDt(stop.departure_datetime) }}</td>
                <td v-if="auth.isAuthenticated" class="text-right">
                  <v-btn size="x-small" color="error" variant="text" icon="mdi-delete" @click="deleteStop(stop.id)" />
                </td>
              </tr>
            </tbody>
          </v-table>
          <div v-else class="text-caption text-medium-emphasis mb-3">Прямой рейс без транзитных посадок.</div>

          <v-form v-if="auth.isAuthenticated" class="d-flex flex-wrap ga-2 mb-5" @submit.prevent="addStop">
            <v-text-field
              v-model.number="newStop.stop_order"
              label="№"
              type="number"
              density="compact"
              variant="outlined"
              hide-details
              style="max-width: 70px"
            />
            <v-text-field
              v-model="newStop.city"
              label="Город посадки"
              density="compact"
              variant="outlined"
              hide-details
              required
            />
            <v-text-field
              v-model="newStop.arrival_datetime"
              label="Прилёт"
              type="datetime-local"
              density="compact"
              variant="outlined"
              hide-details
              required
            />
            <v-text-field
              v-model="newStop.departure_datetime"
              label="Вылет"
              type="datetime-local"
              density="compact"
              variant="outlined"
              hide-details
              required
            />
            <v-btn type="submit" color="primary" size="small" class="align-self-center">+ Посадка</v-btn>
          </v-form>

          <v-divider class="my-3" />

          <h3 class="text-subtitle-1 font-weight-bold mb-2">Допуск членов экипажа к рейсу (M2M)</h3>
          <v-table v-if="activeFlight.crew_admissions.length" density="compact" class="mb-3">
            <thead>
              <tr>
                <th>Сотрудник</th>
                <th>Должность</th>
                <th>Медосмотр</th>
                <th>Допуск</th>
                <th>Примечания</th>
                <th v-if="auth.isAuthenticated"></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="adm in activeFlight.crew_admissions" :key="adm.id">
                <td>{{ adm.employee.full_name }}</td>
                <td>{{ adm.employee.position_display }}</td>
                <td>
                  <v-chip size="x-small" :color="adm.medical_check_passed ? 'success' : 'error'">
                    {{ adm.medical_check_passed ? 'Пройден' : 'Не пройден' }}
                  </v-chip>
                </td>
                <td>
                  <v-chip size="x-small" :color="adm.is_admitted ? 'success' : 'error'">
                    {{ adm.is_admitted ? 'Допущен' : 'Отстранён' }}
                  </v-chip>
                </td>
                <td class="text-caption">{{ adm.notes }}</td>
                <td v-if="auth.isAuthenticated" class="text-right">
                  <v-btn size="x-small" color="primary" variant="text" @click="toggleAdmission(adm)">
                    {{ adm.is_admitted ? 'Отстранить' : 'Допустить' }}
                  </v-btn>
                </td>
              </tr>
            </tbody>
          </v-table>
          <div v-else class="text-caption text-medium-emphasis mb-3">Нет записей о допусках.</div>

          <v-form v-if="auth.isAuthenticated" class="d-flex flex-wrap ga-2" @submit.prevent="addAdmission">
            <v-select
              v-model="newAdmission.employee"
              :items="employees"
              item-title="full_name"
              item-value="id"
              label="Сотрудник"
              density="compact"
              variant="outlined"
              hide-details
              style="min-width: 240px"
              required
            />
            <v-text-field
              v-model="newAdmission.notes"
              label="Примечание"
              density="compact"
              variant="outlined"
              hide-details
            />
            <v-btn type="submit" color="secondary" size="small" class="align-self-center">Выдать допуск</v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-dialog>

    <!-- Диалог создания/редактирования рейса -->
    <v-dialog v-model="formDialog" max-width="560">
      <v-card rounded="lg" class="pa-5">
        <v-card-title class="px-0">
          {{ editingFlight ? `Редактировать рейс ${editingFlight.flight_number}` : 'Новый рейс' }}
        </v-card-title>
        <v-form @submit.prevent="saveFlight">
          <v-text-field v-model="flightForm.flight_number" label="Номер рейса" variant="outlined" required />
          <v-select
            v-model="flightForm.route"
            :items="routes"
            item-title="code"
            item-value="id"
            label="Маршрут"
            variant="outlined"
            required
          />
          <v-select
            v-model="flightForm.aircraft"
            :items="aircrafts"
            item-title="tail_number"
            item-value="id"
            label="Самолёт"
            variant="outlined"
            required
          />
          <v-select
            v-model="flightForm.crew"
            :items="crews"
            item-title="name"
            item-value="id"
            label="Экипаж"
            variant="outlined"
            required
          />
          <v-text-field
            v-model="flightForm.departure_datetime"
            label="Дата и время вылета"
            type="datetime-local"
            variant="outlined"
            required
          />
          <v-text-field
            v-model="flightForm.arrival_datetime"
            label="Дата и время прилёта"
            type="datetime-local"
            variant="outlined"
            required
          />
          <v-text-field
            v-model.number="flightForm.tickets_sold"
            label="Продано билетов"
            type="number"
            min="0"
            variant="outlined"
            required
          />
          <div class="d-flex justify-end ga-2 mt-2">
            <v-btn variant="text" @click="formDialog = false">Отмена</v-btn>
            <v-btn type="submit" color="primary">Сохранить</v-btn>
          </div>
        </v-form>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { inject, onMounted, reactive, ref } from 'vue'
import { airportApi, extractApiError, unwrapList } from '@/api/client'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const notify = inject('notify')

const flights = ref([])
const routes = ref([])
const aircrafts = ref([])
const crews = ref([])
const employees = ref([])

const detailsDialog = ref(false)
const activeFlight = ref(null)
const newStop = reactive({ stop_order: 1, city: '', arrival_datetime: '', departure_datetime: '' })
const newAdmission = reactive({ employee: null, notes: 'Предполётный допуск подтверждён' })

const formDialog = ref(false)
const editingFlight = ref(null)
const flightForm = reactive({
  flight_number: '',
  route: null,
  aircraft: null,
  crew: null,
  departure_datetime: '',
  arrival_datetime: '',
  tickets_sold: 0
})

function formatDt(val) {
  if (!val) return '—'
  return new Date(val).toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' })
}

function toLocalInput(val) {
  if (!val) return ''
  const d = new Date(val)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

async function loadData() {
  try {
    const [flRes, rtRes, acRes, crRes, empRes] = await Promise.all([
      airportApi.getFlightsNested(),
      airportApi.getRoutesNested(),
      airportApi.getAircrafts(),
      airportApi.getCrewsNested(),
      airportApi.getEmployees({ is_employed: true })
    ])
    flights.value = unwrapList(flRes.data)
    routes.value = unwrapList(rtRes.data)
    aircrafts.value = unwrapList(acRes.data)
    crews.value = unwrapList(crRes.data)
    employees.value = unwrapList(empRes.data)
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function refreshActiveFlight() {
  if (!activeFlight.value) return
  const { data } = await airportApi.getFlightNested(activeFlight.value.id)
  activeFlight.value = data
  await loadData()
}

async function openDetails(fl) {
  activeFlight.value = fl
  detailsDialog.value = true
}

async function addStop() {
  try {
    await airportApi.createTransitStop({
      flight: activeFlight.value.id,
      stop_order: newStop.stop_order,
      city: newStop.city,
      arrival_datetime: new Date(newStop.arrival_datetime).toISOString(),
      departure_datetime: new Date(newStop.departure_datetime).toISOString()
    })
    newStop.city = ''
    await refreshActiveFlight()
    notify('Транзитная посадка добавлена')
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function deleteStop(stopId) {
  try {
    await airportApi.deleteTransitStop(stopId)
    await refreshActiveFlight()
    notify('Посадка удалена')
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function addAdmission() {
  try {
    await airportApi.createCrewAdmission({
      flight: activeFlight.value.id,
      employee: newAdmission.employee,
      is_admitted: true,
      medical_check_passed: true,
      notes: newAdmission.notes
    })
    newAdmission.employee = null
    await refreshActiveFlight()
    notify('Допуск оформлен')
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function toggleAdmission(adm) {
  try {
    await airportApi.updateCrewAdmission(adm.id, { is_admitted: !adm.is_admitted })
    await refreshActiveFlight()
    notify('Статус допуска изменён')
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

function openCreateDialog() {
  editingFlight.value = null
  Object.assign(flightForm, {
    flight_number: '',
    route: routes.value[0]?.id || null,
    aircraft: aircrafts.value[0]?.id || null,
    crew: crews.value[0]?.id || null,
    departure_datetime: '',
    arrival_datetime: '',
    tickets_sold: 0
  })
  formDialog.value = true
}

function openEditDialog(fl) {
  editingFlight.value = fl
  Object.assign(flightForm, {
    flight_number: fl.flight_number,
    route: fl.route.id,
    aircraft: fl.aircraft.id,
    crew: fl.crew.id,
    departure_datetime: toLocalInput(fl.departure_datetime),
    arrival_datetime: toLocalInput(fl.arrival_datetime),
    tickets_sold: fl.tickets_sold
  })
  formDialog.value = true
}

async function saveFlight() {
  try {
    const payload = {
      ...flightForm,
      departure_datetime: new Date(flightForm.departure_datetime).toISOString(),
      arrival_datetime: new Date(flightForm.arrival_datetime).toISOString()
    }
    if (editingFlight.value) {
      await airportApi.updateFlight(editingFlight.value.id, payload)
      notify('Рейс обновлён')
    } else {
      await airportApi.createFlight(payload)
      notify('Рейс создан')
    }
    formDialog.value = false
    await loadData()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

async function removeFlight(fl) {
  try {
    await airportApi.deleteFlight(fl.id)
    notify(`Рейс ${fl.flight_number} удалён`)
    await loadData()
  } catch (err) {
    notify(extractApiError(err), 'error')
  }
}

onMounted(loadData)
</script>
