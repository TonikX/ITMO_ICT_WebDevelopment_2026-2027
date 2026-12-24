<template>
  <div>
    <h1 class="mb-4">Главная</h1>

    <v-row>
      <!-- Самолёты в ремонте -->
      <v-col cols="12" md="6">
        <v-card>
          <v-card-title>Самолёты в ремонте</v-card-title>
          <v-card-text>
            <div v-if="loading">Загрузка...</div>
            <div v-else class="text-h3">{{ reports.inRepair ?? '—' }}</div>
          </v-card-text>
        </v-card>
      </v-col>

      <!-- Недозагруженные рейсы -->
      <v-col cols="12" md="6">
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
          <v-card-title>Самый частый маршрут (по самолётам)</v-card-title>
          <v-card-text>
            <div v-if="loading">Загрузка...</div>
            <v-table v-else density="compact">
              <thead>
                <tr>
                  <th>Борт</th>
                  <th>Route ID</th>
                  <th>Рейсов</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(info, board) in reports.mostFrequentRoute" :key="board">
                  <td>{{ board }}</td>
                  <td>{{ info.route_id }}</td>
                  <td>{{ info.flights_count }}</td>
                </tr>
              </tbody>
            </v-table>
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
})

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

  // Справочники (маршруты + аэропорты) — для подписи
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

  loading.value = false
}

onMounted(loadAll)
</script>