
<template>
  <v-container>
    <h1 class="mb-5">Управление рейсами</h1>

    <v-btn color="primary" class="mb-5" @click="openAddForm">
      Добавить рейс
    </v-btn>

    <!-- Форма добавления и редактирования -->
    <v-card v-if="showForm" class="pa-4 mb-5">
      <h2 class="mb-3">
        {{ editingId ? 'Изменить рейс' : 'Новый рейс' }}
      </h2>

      <v-text-field
        label="Номер рейса"
        v-model="formFlight.number"
        variant="outlined"
      />

      <v-select
        label="Маршрут"
        v-model="formFlight.route"
        :items="routes"
        item-title="name"
        item-value="route_id"
        variant="outlined"
      />

      <v-select
        label="Самолёт"
        v-model="formFlight.aircraft"
        :items="aircraftList"
        item-title="aircraft_register_number"
        item-value="aircraft_id"
        variant="outlined"
      />

      <v-select
        label="Экипаж"
        v-model="formFlight.crew"
        :items="crews"
        item-title="crew_name"
        item-value="crew_id"
        variant="outlined"
      />

      <v-text-field
        label="Дата и время вылета"
        v-model="formFlight.departure"
        type="datetime-local"
        variant="outlined"
      />

      <v-text-field
        label="Дата и время прилёта"
        v-model="formFlight.arrival"
        type="datetime-local"
        variant="outlined"
      />

      <v-text-field
        label="Продано билетов"
        v-model.number="formFlight.soldTickets"
        type="number"
        variant="outlined"
      />

      <v-btn color="primary" class="mr-2" @click="saveFlight">
        Сохранить
      </v-btn>

      <v-btn color="grey" variant="outlined" @click="closeForm">
        Отмена
      </v-btn>
    </v-card>

    <p v-if="loading">Загрузка данных...</p>

    <p v-if="errorMessage" class="text-error mb-3">
      {{ errorMessage }}
    </p>

    <!-- Таблица рейсов -->
    <v-table v-if="!loading">
      <thead>
        <tr>
          <th>Номер рейса</th>
          <th>Маршрут</th>
          <th>Самолёт</th>
          <th>Экипаж</th>
          <th>Вылет</th>
          <th>Прилёт</th>
          <th>Продано билетов</th>
          <th>Действия</th>
        </tr>
      </thead>

      <tbody>
        <tr
          v-for="flight in flights"
          :key="flight.flight_id"
        >
          <td>{{ flight.flight_number }}</td>
          <td>{{ flight.route }}</td>
          <td>{{ flight.aircraft }}</td>
          <td>{{ flight.crew }}</td>
          <td>{{ formatDate(flight.departure_datetime) }}</td>
          <td>{{ formatDate(flight.arrival_datetime) }}</td>
          <td>{{ flight.sold_tickets ?? '—' }}</td>

          <td>
            <v-btn
              icon="mdi-pencil"
              color="primary"
              size="small"
              variant="text"
              @click="editFlight(flight)"
            />

            <v-btn
              icon="mdi-delete"
              color="error"
              size="small"
              variant="text"
              @click="deleteFlight(flight.flight_id)"
            />
          </td>
        </tr>

        <tr v-if="flights.length === 0">
          <td colspan="8">Рейсов пока нет</td>
        </tr>
      </tbody>
    </v-table>
  </v-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api/axios'

const showForm = ref(false)
const loading = ref(false)
const errorMessage = ref('')

const flights = ref([])
const routes = ref([])
const aircraftList = ref([])
const crews = ref([])
const airports = ref([])

const editingId = ref(null)

const formFlight = ref({
  number: '',
  route: null,
  aircraft: null,
  crew: null,
  departure: '',
  arrival: '',
  soldTickets: 0
})

// Преобразуем дату для поля datetime-local
function toLocalInputDate(date) {
  if (!date) return ''

  const value = new Date(date)
  const offset = value.getTimezoneOffset() * 60000

  return new Date(value.getTime() - offset)
    .toISOString()
    .slice(0, 16)
}

// Форматируем дату для таблицы
function formatDate(date) {
  if (!date) return '—'

  return new Date(date).toLocaleString('ru-RU')
}

// Получаем название аэропорта по ID
function getAirportName(airportId) {
  const airport = airports.value.find(
    item => item.airport_id === airportId
  )

  return airport?.airport_name || `Аэропорт ${airportId}`
}

// Формируем названия маршрутов
function prepareRoutes(routeList) {
  return routeList.map(route => ({
    ...route,
    name:
      `${getAirportName(route.departure_point)} → ` +
      `${getAirportName(route.destination_point)}`
  }))
}

// Загружаем все необходимые данные
async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [
      flightsResponse,
      routesResponse,
      aircraftResponse,
      crewsResponse,
      airportsResponse
    ] = await Promise.all([
      api.get('flights/'),
      api.get('routes/'),
      api.get('aircrafts/'),
      api.get('crews/'),
      api.get('airports/')
    ])

    flights.value = flightsResponse.data
    aircraftList.value = aircraftResponse.data
    crews.value = crewsResponse.data
    airports.value = airportsResponse.data

    routes.value = prepareRoutes(routesResponse.data)

  } catch (error) {
    console.error('Ошибка загрузки данных:', error)
    errorMessage.value = 'Не удалось загрузить данные'
  } finally {
    loading.value = false
  }
}

// Открываем форму добавления
function openAddForm() {
  editingId.value = null

  formFlight.value = {
    number: '',
    route: null,
    aircraft: null,
    crew: null,
    departure: '',
    arrival: '',
    soldTickets: 0
  }

  errorMessage.value = ''
  showForm.value = true
}

// Открываем форму редактирования
function editFlight(flight) {
  editingId.value = flight.flight_id

  // В списке рейсов маршрут, самолёт и экипаж
  // приходят в виде строк. Находим их ID в справочниках.
  const route = routes.value.find(
    item =>
      item.name === flight.route
  )

  const aircraft = aircraftList.value.find(
    item =>
      `${item.aircraft_register_number} (${getAircraftModel(item.aircraft_type)})`
      === flight.aircraft
  )

  const crew = crews.value.find(
    item => item.crew_name === flight.crew
  )

  formFlight.value = {
    number: flight.flight_number,
    route: route?.route_id ?? null,
    aircraft: aircraft?.aircraft_id ?? null,
    crew: crew?.crew_id ?? null,
    departure: toLocalInputDate(flight.departure_datetime),
    arrival: toLocalInputDate(flight.arrival_datetime),
    soldTickets: flight.sold_tickets ?? 0
  }

  errorMessage.value = ''
  showForm.value = true
}

// Получаем модель самолёта для поиска
function getAircraftModel(typeId) {
  // В списке самолётов тип хранится как ID.
  // Для поиска используем название из отображаемого рейса,
  // если оно доступно в данных.
  return aircraftList.value.find(
    item => item.aircraft_type === typeId
  )?.aircraft_type_name || ''
}

// Сохраняем рейс
async function saveFlight() {
  const flight = formFlight.value

  if (
    !flight.number ||
    !flight.route ||
    !flight.aircraft ||
    !flight.crew ||
    !flight.departure ||
    !flight.arrival
  ) {
    errorMessage.value = 'Заполните все обязательные поля'
    return
  }

  const data = {
    flight_number: flight.number,
    route: flight.route,
    aircraft: flight.aircraft,
    crew: flight.crew,
    departure_datetime: new Date(flight.departure).toISOString(),
    arrival_datetime: new Date(flight.arrival).toISOString(),
    sold_tickets: flight.soldTickets
  }

  errorMessage.value = ''

  try {
    if (editingId.value) {
      await api.put(
        `flights/edit/${editingId.value}/`,
        data
      )
    } else {
      await api.post('flights/create/', data)
    }

    await loadData()
    closeForm()

  } catch (error) {
    console.error('Ошибка сохранения рейса:', error)
    errorMessage.value = 'Не удалось сохранить рейс. Проверьте данные.'
  }
}

// Удаляем рейс
async function deleteFlight(id) {
  const confirmed = window.confirm(
    'Вы действительно хотите удалить этот рейс?'
  )

  if (!confirmed) return

  errorMessage.value = ''

  try {
    await api.delete(`flights/edit/${id}/`)
    await loadData()

  } catch (error) {
    console.error('Ошибка удаления рейса:', error)
    errorMessage.value = 'Не удалось удалить рейс'
  }
}

// Закрываем форму
function closeForm() {
  showForm.value = false
  editingId.value = null
}

onMounted(() => {
  loadData()
})
</script>
