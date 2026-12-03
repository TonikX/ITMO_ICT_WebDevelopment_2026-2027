<template>
  <div>
    <v-row class="mb-4">
      <v-col cols="12" sm="6" md="3">
        <v-card elevation="2" rounded="lg" class="pa-4">
          <div class="d-flex justify-space-between align-center">
            <div>
              <div class="text-caption text-medium-emphasis">Бортов владельца</div>
              <div class="text-h4 font-weight-bold mt-1">{{ ownerReport?.total_aircrafts ?? '—' }}</div>
              <div class="text-caption text-success mt-1">
                В строю: {{ ownerReport?.total_in_service ?? 0 }} · Ремонт: {{ ownerReport?.total_in_repair ?? 0 }}
              </div>
            </div>
            <v-avatar color="primary" variant="tonal" size="48">
              <v-icon icon="mdi-airplane" size="26" />
            </v-avatar>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" sm="6" md="3">
        <v-card elevation="2" rounded="lg" class="pa-4">
          <div class="d-flex justify-space-between align-center">
            <div>
              <div class="text-caption text-medium-emphasis">Всего бортов в ремонте</div>
              <div class="text-h4 font-weight-bold text-warning mt-1">{{ repairData.in_repair_count }}</div>
              <div class="text-caption text-medium-emphasis mt-1">По всем авиакомпаниям</div>
            </div>
            <v-avatar color="warning" variant="tonal" size="48">
              <v-icon icon="mdi-wrench" size="26" />
            </v-avatar>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" sm="6" md="3">
        <v-card elevation="2" rounded="lg" class="pa-4">
          <div class="d-flex justify-space-between align-center">
            <div>
              <div class="text-caption text-medium-emphasis">Маршруты (&lt; {{ underfillPercent }}% мест)</div>
              <div class="text-h4 font-weight-bold text-error mt-1">{{ underfilled.routes_count }}</div>
              <div class="text-caption text-medium-emphasis mt-1">Требуют допродажи билетов</div>
            </div>
            <v-avatar color="error" variant="tonal" size="48">
              <v-icon icon="mdi-seat-passenger" size="26" />
            </v-avatar>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" sm="6" md="3">
        <v-card elevation="2" rounded="lg" class="pa-4">
          <div class="d-flex justify-space-between align-center">
            <div>
              <div class="text-caption text-medium-emphasis">Сотрудников (всего)</div>
              <div class="text-h4 font-weight-bold text-secondary mt-1">{{ totalActiveEmployees }}</div>
              <div class="text-caption text-medium-emphasis mt-1">Активных в штате</div>
            </div>
            <v-avatar color="secondary" variant="tonal" size="48">
              <v-icon icon="mdi-account-tie" size="26" />
            </v-avatar>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <v-row>
      <!-- Запрос 1: Самая частая марка самолёта на маршруте -->
      <v-col cols="12" md="6">
        <v-card elevation="2" rounded="lg" class="pa-4 h-100">
          <div class="d-flex align-center justify-space-between mb-3">
            <h2 class="text-subtitle-1 font-weight-bold">
              1. Частая марка самолёта на маршруте
            </h2>
            <v-select
              v-model="selectedRouteId"
              :items="routeFilterOptions"
              item-title="title"
              item-value="value"
              density="compact"
              variant="outlined"
              hide-details
              style="max-width: 240px"
              @update:model-value="loadMostFrequent"
            />
          </div>

          <div v-if="selectedRouteId && frequentSingle">
            <v-alert type="info" variant="tonal" class="mb-3">
              <strong>Маршрут {{ frequentSingle.route?.code }}</strong>: чаще всего летает
              <strong>{{ frequentSingle.most_frequent_aircraft_type?.aircraft_type_name || 'нет рейсов' }}</strong>
              <span v-if="frequentSingle.most_frequent_aircraft_type">
                ({{ frequentSingle.most_frequent_aircraft_type.flights_count }} рейс.)
              </span>
            </v-alert>
            <v-table density="compact">
              <thead>
                <tr>
                  <th>Марка самолёта</th>
                  <th>Производитель</th>
                  <th class="text-right">Рейсов</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in frequentSingle.breakdown" :key="item.aircraft_type_id">
                  <td>{{ item.aircraft_type_name }}</td>
                  <td>{{ item.manufacturer }}</td>
                  <td class="text-right font-weight-bold">{{ item.flights_count }}</td>
                </tr>
              </tbody>
            </v-table>
          </div>

          <v-table v-else density="compact">
            <thead>
              <tr>
                <th>Маршрут</th>
                <th>Основная марка ВС</th>
                <th class="text-right">Рейсов</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in frequentAll" :key="r.route_id">
                <td>
                  <strong>{{ r.route_code }}</strong> · {{ r.route_name }}
                </td>
                <td>{{ r.most_frequent_aircraft_type?.aircraft_type_name || 'Нет рейсов' }}</td>
                <td class="text-right font-weight-bold">
                  {{ r.most_frequent_aircraft_type?.flights_count ?? 0 }}
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>

      <!-- Запрос 2: Маршруты с заполняемостью менее XX% -->
      <v-col cols="12" md="6">
        <v-card elevation="2" rounded="lg" class="pa-4 h-100">
          <div class="d-flex align-center justify-space-between mb-3">
            <h2 class="text-subtitle-1 font-weight-bold">
              2. Маршруты с заполненностью менее {{ underfillPercent }}%
            </h2>
            <v-text-field
              v-model.number="underfillPercent"
              type="number"
              min="1"
              max="100"
              suffix="%"
              density="compact"
              variant="outlined"
              hide-details
              style="max-width: 110px"
              @update:model-value="loadUnderfilled"
            />
          </div>

          <v-alert v-if="!underfilled.routes.length" type="success" variant="tonal">
            Все рейсы заполнены на {{ underfillPercent }}% и более.
          </v-alert>

          <v-table v-else density="compact">
            <thead>
              <tr>
                <th>Маршрут</th>
                <th>Рейсы с низкой загрузкой</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="rt in underfilled.routes" :key="rt.route_id">
                <td>
                  <strong>{{ rt.code }}</strong><br />
                  <span class="text-caption">{{ rt.departure_city }} → {{ rt.destination_city }}</span>
                </td>
                <td>
                  <v-chip
                    v-for="fl in rt.underfilled_flights"
                    :key="fl.flight_id"
                    size="small"
                    color="error"
                    variant="tonal"
                    class="ma-1"
                  >
                    {{ fl.flight_number }}: {{ fl.tickets_sold }}/{{ fl.total_seats }} ({{ fl.occupancy_percent }}%)
                  </v-chip>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>

      <!-- Запрос 3: Наличие свободных мест на рейс -->
      <v-col cols="12" md="6">
        <v-card elevation="2" rounded="lg" class="pa-4 h-100">
          <div class="d-flex align-center justify-space-between mb-3">
            <h2 class="text-subtitle-1 font-weight-bold">
              3. Свободные места на заданный рейс
            </h2>
            <v-select
              v-model="selectedFlightId"
              :items="flights"
              item-title="flight_number"
              item-value="id"
              density="compact"
              variant="outlined"
              hide-details
              style="max-width: 200px"
              @update:model-value="loadFlightSeats"
            />
          </div>

          <div v-if="flightSeats" class="pa-2">
            <div class="d-flex justify-space-between mb-1">
              <span><strong>{{ flightSeats.flight_number }}</strong> ({{ flightSeats.route }})</span>
              <v-chip :color="flightSeats.has_available_seats ? 'success' : 'error'" size="small">
                {{ flightSeats.has_available_seats ? `Свободно мест: ${flightSeats.available_seats}` : 'Мест нет' }}
              </v-chip>
            </div>
            <v-progress-linear
              :model-value="flightSeats.occupancy_percent"
              :color="flightSeats.has_available_seats ? 'primary' : 'error'"
              height="18"
              rounded
              class="my-2"
            >
              <template #default>
                <span class="text-caption font-weight-bold text-white">
                  {{ flightSeats.tickets_sold }} / {{ flightSeats.total_seats }} ({{ flightSeats.occupancy_percent }}%)
                </span>
              </template>
            </v-progress-linear>
          </div>
        </v-card>
      </v-col>

      <!-- Запрос 4 и 5: Борты в ремонте + Работники компаний -->
      <v-col cols="12" md="6">
        <v-card elevation="2" rounded="lg" class="pa-4 h-100">
          <h2 class="text-subtitle-1 font-weight-bold mb-3">
            4–5. Штат авиакомпаний и борты в ремонте
          </h2>
          <v-table density="compact" class="mb-4">
            <thead>
              <tr>
                <th>Авиакомпания</th>
                <th class="text-right">В штате</th>
                <th class="text-right">Уволено</th>
                <th class="text-right">Всего</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="al in employeesCount" :key="al.airline_id">
                <td>
                  {{ al.name }}
                  <v-chip v-if="al.is_owner" size="x-small" color="primary" class="ml-1">Владелец</v-chip>
                </td>
                <td class="text-right text-success font-weight-bold">{{ al.active_employees_count }}</td>
                <td class="text-right text-error">{{ al.fired_employees_count }}</td>
                <td class="text-right">{{ al.total_employees_count }}</td>
              </tr>
            </tbody>
          </v-table>

          <div class="text-subtitle-2 font-weight-bold mb-1">
            Самолёты в ремонте ({{ repairData.in_repair_count }}):
          </div>
          <div class="d-flex flex-wrap ga-2">
            <v-chip
              v-for="ac in repairData.aircrafts"
              :key="ac.id"
              color="warning"
              variant="tonal"
              prepend-icon="mdi-wrench"
            >
              {{ ac.tail_number }} · {{ ac.aircraft_type_name }} ({{ ac.airline_name }})
            </v-chip>
          </div>
        </v-card>
      </v-col>

      <!-- Отчёт: Борта компании-владельца по маркам -->
      <v-col cols="12">
        <v-card elevation="2" rounded="lg" class="pa-4">
          <div class="d-flex justify-space-between align-center mb-3">
            <div>
              <h2 class="text-h6 font-weight-bold">
                Отчёт о парке воздушных судов компании-владельца
              </h2>
              <div class="text-caption text-medium-emphasis">
                {{ ownerReport?.owner_airline?.name }} ({{ ownerReport?.owner_airline?.iata_code }})
              </div>
            </div>
            <v-btn color="primary" variant="tonal" prepend-icon="mdi-refresh" @click="loadAll">
              Обновить отчёт
            </v-btn>
          </div>

          <v-table density="comfortable">
            <thead>
              <tr>
                <th>Марка ВС</th>
                <th>Производитель</th>
                <th class="text-right">Мест</th>
                <th class="text-right">Скорость (км/ч)</th>
                <th class="text-right">Дальность (км)</th>
                <th class="text-right">Всего бортов</th>
                <th class="text-right">В строю / Ремонт</th>
                <th>Бортовые номера</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in ownerReport?.fleet_by_type || []" :key="row.aircraft_type_id">
                <td class="font-weight-bold">{{ row.brand_name }}</td>
                <td>{{ row.manufacturer }}</td>
                <td class="text-right">{{ row.seats_count }}</td>
                <td class="text-right">{{ row.cruise_speed_kmh }}</td>
                <td class="text-right">{{ row.max_range_km }}</td>
                <td class="text-right font-weight-bold">{{ row.aircraft_count }}</td>
                <td class="text-right">
                  <span class="text-success font-weight-bold">{{ row.in_service_count }}</span> /
                  <span class="text-warning font-weight-bold">{{ row.in_repair_count }}</span>
                </td>
                <td>
                  <v-chip
                    v-for="ac in row.aircrafts"
                    :key="ac.id"
                    size="x-small"
                    :color="ac.status === 'repair' ? 'warning' : 'success'"
                    class="mr-1"
                  >
                    {{ ac.tail_number }}
                  </v-chip>
                </td>
              </tr>
            </tbody>
          </v-table>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script setup>
import { computed, inject, onMounted, ref } from 'vue'
import { airportApi, extractApiError, unwrapList } from '@/api/client'

const notify = inject('notify')

const ownerReport = ref(null)
const repairData = ref({ in_repair_count: 0, aircrafts: [] })
const underfillPercent = ref(50)
const underfilled = ref({ routes_count: 0, routes: [] })
const employeesCount = ref([])
const routes = ref([])
const selectedRouteId = ref(null)
const frequentAll = ref([])
const frequentSingle = ref(null)
const flights = ref([])
const selectedFlightId = ref(null)
const flightSeats = ref(null)

const routeFilterOptions = computed(() => [
  { title: 'Все маршруты', value: null },
  ...routes.value.map((r) => ({ title: `${r.code} (${r.departure_city} → ${r.destination_city})`, value: r.id }))
])

const totalActiveEmployees = computed(() =>
  employeesCount.value.reduce((acc, row) => acc + (row.active_employees_count || 0), 0)
)

async function loadMostFrequent() {
  const { data } = await airportApi.getMostFrequentAircraftType(selectedRouteId.value)
  if (selectedRouteId.value) {
    frequentSingle.value = data
  } else {
    frequentSingle.value = null
    frequentAll.value = data.routes || []
  }
}

async function loadUnderfilled() {
  const pct = Number(underfillPercent.value) || 50
  const { data } = await airportApi.getUnderfilledRoutes(pct)
  underfilled.value = data
}

async function loadFlightSeats() {
  if (!selectedFlightId.value) return
  const { data } = await airportApi.getFlightAvailableSeats(selectedFlightId.value)
  flightSeats.value = data
}

async function loadAll() {
  try {
    const [repRes, repAirRes, empRes, rtRes, flRes] = await Promise.all([
      airportApi.getOwnerFleetReport(),
      airportApi.getAircraftsInRepair(),
      airportApi.getAirlineEmployeesCount(),
      airportApi.getRoutesNested(),
      airportApi.getFlightsNested()
    ])
    ownerReport.value = repRes.data
    repairData.value = repAirRes.data
    employeesCount.value = empRes.data.airlines || []
    routes.value = unwrapList(rtRes.data)
    flights.value = unwrapList(flRes.data)
    if (!selectedFlightId.value && flights.value.length) {
      selectedFlightId.value = flights.value[0].id
    }
    await Promise.all([loadMostFrequent(), loadUnderfilled(), loadFlightSeats()])
  } catch (err) {
    notify(extractApiError(err, 'Не удалось загрузить аналитику'), 'error')
  }
}

onMounted(loadAll)
</script>
