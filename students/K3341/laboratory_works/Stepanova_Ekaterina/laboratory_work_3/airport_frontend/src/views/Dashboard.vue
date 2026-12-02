
<template>
  <v-container>
    <h1 class="mb-5">Главная страница аэропорта</h1>

    <p class="mb-5">
      Информационная система управления аэропортом
    </p>

    <p v-if="loading">Загрузка данных...</p>

    <p v-if="errorMessage" class="text-error mb-3">
      {{ errorMessage }}
    </p>

    <v-row v-if="!loading">
      <v-col cols="12" sm="6" md="3">
        <v-card class="pa-4">
          <h3>Рейсы</h3>
          <h1>{{ flights.length }}</h1>
        </v-card>
      </v-col>

      <v-col cols="12" sm="6" md="3">
        <v-card class="pa-4">
          <h3>Самолёты</h3>
          <h1>{{ aircraft.length }}</h1>
        </v-card>
      </v-col>

      <v-col cols="12" sm="6" md="3">
        <v-card class="pa-4">
          <h3>Экипажи</h3>
          <h1>{{ crews.length }}</h1>
        </v-card>
      </v-col>

      <v-col cols="12" sm="6" md="3">
        <v-card class="pa-4">
          <h3>Компании</h3>
          <h1>{{ companies.length }}</h1>
        </v-card>
      </v-col>
    </v-row>

    <h2 class="mt-8 mb-4">Список рейсов</h2>

    <v-table v-if="!loading">
      <thead>
        <tr>
          <th>Номер рейса</th>
          <th>Маршрут</th>
          <th>Самолёт</th>
          <th>Вылет</th>
          <th>Прилёт</th>
        </tr>
      </thead>

      <tbody>
        <tr
          v-for="flight in sortedFlights"
          :key="flight.flight_id"
        >
          <td>{{ flight.flight_number }}</td>
          <td>{{ flight.route }}</td>
          <td>{{ flight.aircraft }}</td>
          <td>{{ formatDate(flight.departure_datetime) }}</td>
          <td>{{ formatDate(flight.arrival_datetime) }}</td>
        </tr>

        <tr v-if="flights.length === 0">
          <td colspan="5">Рейсов пока нет</td>
        </tr>
      </tbody>
    </v-table>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api/axios'

const flights = ref([])
const aircraft = ref([])
const crews = ref([])
const companies = ref([])

const loading = ref(false)
const errorMessage = ref('')

// Сортируем рейсы по времени вылета
const sortedFlights = computed(() => {
  return [...flights.value].sort(
    (a, b) =>
      new Date(a.departure_datetime) -
      new Date(b.departure_datetime)
  )
})

// Форматируем дату
function formatDate(date) {
  if (!date) return '—'

  return new Date(date).toLocaleString('ru-RU')
}

// Загружаем данные
async function loadData() {
  loading.value = true
  errorMessage.value = ''

  try {
    const [
      flightsResponse,
      aircraftResponse,
      crewsResponse,
      companiesResponse
    ] = await Promise.all([
      api.get('flights/'),
      api.get('aircrafts/'),
      api.get('crews/'),
      api.get('companies/')
    ])

    flights.value = flightsResponse.data
    aircraft.value = aircraftResponse.data
    crews.value = crewsResponse.data
    companies.value = companiesResponse.data

  } catch (error) {
    console.error('Ошибка загрузки главной страницы:', error)
    errorMessage.value = 'Не удалось загрузить информацию'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>
