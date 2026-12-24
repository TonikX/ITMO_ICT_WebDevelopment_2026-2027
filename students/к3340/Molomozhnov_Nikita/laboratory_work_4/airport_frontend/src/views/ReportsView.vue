<template>
  <div>
    <h1 class="mb-4">Отчёты и аналитика</h1>

    <v-row>
      <!-- Самолёты в ремонте -->
      <v-col cols="12" md="4">
        <v-card>
          <v-card-title>Самолёты в ремонте</v-card-title>
          <v-card-text>
            <div v-if="loading">Загрузка...</div>
            <div v-else class="text-h3">{{ reports.inRepair ?? '—' }}</div>
          </v-card-text>
        </v-card>
      </v-col>

      <!-- Недозагруженные рейсы -->
      <v-col cols="12" md="8">
        <v-card>
          <v-card-title>
            Недозагруженные рейсы
            <span v-if="reports.underfilled?.percent_threshold" class="text-caption text-medium-emphasis">
              (порог {{ reports.underfilled.percent_threshold }}%)
            </span>
          </v-card-title>
          <v-card-text>
            <div v-if="loading">Загрузка...</div>
            <div v-else-if="!reports.underfilled?.routes?.length">
              Нет недозагруженных рейсов
            </div>
            <v-table v-else density="compact">
              <thead>
                <tr>
                  <th>Маршрут</th>
                  <th>Недозагруженных рейсов</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(r, i) in reports.underfilled.routes" :key="i">
                  <td>{{ routeLabel(r.route) }}</td>
                  <td>{{ r.count }}</td>
                </tr>
              </tbody>
            </v-table>
          </v-card-text>
        </v-card>
      </v-col>

      <!-- Сотрудники по компаниям -->
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Сотрудники по компаниям</v-card-title>
          <v-card-text>
            <div v-if="loading">Загрузка...</div>
            <v-table v-else density="compact">
              <thead>
                <tr>
                  <th>Компания</th>
                  <th>Сотрудников</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(c, i) in reports.employeesByCompany" :key="i">
                  <td>{{ c.company_name || c.company__name || c.company || c.name }}</td>
                  <td>{{ c.count }}</td>
                </tr>
              </tbody>
            </v-table>
          </v-card-text>
        </v-card>
      </v-col>

      <!-- Самый частый маршрут -->
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Самый частый маршрут</v-card-title>
          <v-card-text>
            <div v-if="loading">Загрузка...</div>
            <v-table v-else density="compact">
              <thead>
                <tr>
                  <th>Борт</th>
                  <th>Маршрут</th>
                  <th>Рейсов</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(info, board) in reports.mostFrequentRoute" :key="board">
                  <td>{{ board }}</td>
                  <td>{{ routeLabel(info.route_id) }}</td>
                  <td>{{ info.flights_count }}</td>
                </tr>
              </tbody>
            </v-table>
          </v-card-text>
        </v-card>
      </v-col>

      <!-- Самолёты по типам -->
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>
            Самолёты по типам
            <span v-if="reports.companyAircrafts?.total_aircrafts" class="text-caption text-medium-emphasis">
              (всего: {{ reports.companyAircrafts.total_aircrafts }})
            </span>
          </v-card-title>
          <v-card-text>
            <div v-if="loading">Загрузка...</div>
            <v-table v-else density="compact">
              <thead>
                <tr>
                  <th>Модель</th>
                  <th>Производитель</th>
                  <th>Кол-во</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="t in reports.companyAircrafts?.by_type || []" :key="t.aircraft_type__model">
                  <td>{{ t.aircraft_type__model }}</td>
                  <td>{{ t.aircraft_type__manufacturer }}</td>
                  <td>{{ t.count }}</td>
                </tr>
              </tbody>
            </v-table>
          </v-card-text>
        </v-card>
      </v-col>

      <!-- Свободные места рейса -->
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Свободные места рейса</v-card-title>
          <v-card-text>
            <v-select
              label="Выберите рейс"
              v-model="selectedFlight"
              :items="flights"
              item-title="flight_number"
              item-value="id"
              density="compact"
              @update:modelValue="loadFreeSeats"
            />

            <div v-if="freeSeatsLoading">Загрузка...</div>

            <div v-else-if="freeSeats && !freeSeats.error">
              <v-row class="mt-2">
                <v-col cols="6">
                  <div class="text-caption text-medium-emphasis">Рейс</div>
                  <div class="text-h6">{{ freeSeats.flight_number }}</div>
                </v-col>
                <v-col cols="6">
                  <div class="text-caption text-medium-emphasis">Всего мест</div>
                  <div class="text-h6">{{ freeSeats.seats_total }}</div>
                </v-col>
                <v-col cols="6">
                  <div class="text-caption text-medium-emphasis">Продано билетов</div>
                  <div class="text-h6">{{ freeSeats.tickets_sold }}</div>
                </v-col>
                <v-col cols="6">
                  <div class="text-caption text-medium-emphasis">Свободно</div>
                  <div class="text-h6" :class="freeSeats.free_seats === 0 ? 'text-red' : 'text-green'">
                    {{ freeSeats.free_seats }}
                  </div>
                </v-col>
              </v-row>

              <v-progress-linear
                :model-value="freeSeats.seats_total ? (freeSeats.tickets_sold / freeSeats.seats_total) * 100 : 0"
                color="primary"
                height="8"
                rounded
                class="mt-3"
              />
              <div class="text-caption text-medium-emphasis mt-1">
                Загрузка: {{ freeSeats.seats_total ? Math.round((freeSeats.tickets_sold / freeSeats.seats_total) * 100) : 0 }}%
              </div>
            </div>

            <div v-else-if="freeSeats?.error" class="text-red">
              Ошибка: {{ JSON.stringify(freeSeats.error) }}
            </div>

            <div v-else class="text-medium-emphasis">Выберите рейс</div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import http from '@/api/http'

const loading = ref(true)
const reports = ref({
  inRepair: null,
  underfilled: null,
  employeesByCompany: null,
  mostFrequentRoute: null,
  companyAircrafts: null,
})

const flights = ref([])
const selectedFlight = ref(null)
const freeSeats = ref(null)
const freeSeatsLoading = ref(false)

const routes = ref([])
const airports = ref([])

function airportName(id) {
  const a = airports.value.find((x) => x.id === id)
  return a ? `${a.name} (${a.city})` : id
}

function routeLabel(id) {
  const r = routes.value.find((x) => x.id === id)
  if (!r) return `Маршрут #${id}`
  return `${airportName(r.departure_airport)} → ${airportName(r.destination_airport)}`
}

async function loadAll() {
  loading.value = true

  // Справочники для подписи маршрутов
  try {
    const [r, ap] = await Promise.all([
      http.get('/api/airport/routes/'),
      http.get('/api/airport/airports/'),
    ])
    routes.value = r.data
    airports.value = ap.data
  } catch (e) {
    routes.value = []
    airports.value = []
  }

  try {
    const { data } = await http.get('/api/airport/analytics/aircraft-in-repair/')
    reports.value.inRepair = data.aircraft_in_repair
  } catch (e) {
    reports.value.inRepair = '—'
  }

  try {
    const { data } = await http.get('/api/airport/analytics/underfilled-routes/')
    reports.value.underfilled = data
  } catch (e) {
    reports.value.underfilled = { routes: [] }
  }

  try {
    const { data } = await http.get('/api/airport/analytics/company-employees/')
    reports.value.employeesByCompany = data
  } catch (e) {
    reports.value.employeesByCompany = []
  }

  try {
    const { data } = await http.get('/api/airport/analytics/aircraft-most-frequent-route/')
    reports.value.mostFrequentRoute = data
  } catch (e) {
    reports.value.mostFrequentRoute = {}
  }

  try {
    const { data } = await http.get('/api/airport/analytics/company-aircrafts-report/')
    reports.value.companyAircrafts = data
  } catch (e) {
    reports.value.companyAircrafts = {}
  }

  try {
    const { data } = await http.get('/api/airport/flights/')
    flights.value = data
  } catch (e) {
    flights.value = []
  }

  loading.value = false
}

async function loadFreeSeats() {
  if (!selectedFlight.value) return
  freeSeatsLoading.value = true
  try {
    const { data } = await http.get(`/api/airport/analytics/flights/${selectedFlight.value}/free-seats/`)
    freeSeats.value = data
  } catch (e) {
    freeSeats.value = { error: e.response?.data || e.message }
  } finally {
    freeSeatsLoading.value = false
  }
}

onMounted(loadAll)
</script>