<template>
  <v-card>
    <v-card-title>Автопарк по типам автобусов</v-card-title>
    <v-card-text>
      <v-alert v-if="errorMessage" type="error" class="mb-4">
        {{ errorMessage }}
      </v-alert>

      <v-row align="center">
        <v-col cols="12" md="6">
          <v-text-field v-model="typeSearch" label="Поиск по типу автобуса" clearable />
        </v-col>
        <v-col cols="6" md="2">
          <v-text-field
            v-model="capacityMin"
            label="Вместимость от"
            type="number"
            min="0"
          />
        </v-col>
        <v-col cols="6" md="2">
          <v-text-field
            v-model="capacityMax"
            label="Вместимость до"
            type="number"
            min="0"
          />
        </v-col>
        <v-col cols="12" md="2">
          <v-btn color="primary" :loading="loading" @click="fetchReport">
            Применить
          </v-btn>
        </v-col>
      </v-row>

      <v-progress-linear v-if="loading" indeterminate class="mb-4" />
      <v-alert v-else-if="!busTypes.length" type="info" variant="tonal">
        Нет данных о типах автобусов с назначенными рейсами.
      </v-alert>
      <v-expansion-panels v-else>
        <v-expansion-panel
          v-for="busType in busTypes"
          :key="busType.id"
          :title="`${busType.type_name} · ${busType.capacity} мест`"
        >
          <v-expansion-panel-text>
            <v-alert v-if="!busType.routes.length" type="info" variant="tonal">
              Для этого типа автобусов маршруты не назначены.
            </v-alert>
            <v-card
              v-for="route in busType.routes"
              :key="route.id"
              variant="outlined"
              class="mb-4"
            >
              <v-card-title>
                Маршрут №{{ route.route_number }}: {{ route.start_point }} — {{ route.end_point }}
              </v-card-title>
              <v-card-text>
                <div class="mb-3">
                  Движение: {{ route.movement_start }}–{{ route.movement_end }};
                  интервал: {{ route.interval_minutes }} мин.;
                  продолжительность: {{ route.duration_minutes }} мин.
                </div>
                <strong>Автобусы</strong>
                <ul>
                  <li v-for="bus in route.buses" :key="bus.id">
                    {{ bus.registration_number }}
                    <span v-if="bus.bus_type">— {{ bus.bus_type.type_name }}, {{ bus.bus_type.capacity }} мест</span>
                  </li>
                  <li v-if="!route.buses.length">Не назначены</li>
                </ul>
                <strong>Водители</strong>
                <ul>
                  <li v-for="driver in route.drivers" :key="driver.id">
                    {{ driver.surname }} {{ driver.name }} {{ driver.patronymic || '' }}
                    <span v-if="driver.phone">— {{ driver.phone }}</span>
                  </li>
                  <li v-if="!route.drivers.length">Не назначены</li>
                </ul>
              </v-card-text>
            </v-card>
          </v-expansion-panel-text>
        </v-expansion-panel>
      </v-expansion-panels>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '@/api'

export default {
  name: 'FleetByBusTypeReport',
  data() {
    return {
      busTypes: [],
      typeSearch: '',
      capacityMin: '',
      capacityMax: '',
      loading: false,
      errorMessage: '',
    }
  },
  methods: {
    async fetchReport() {
      this.loading = true
      this.errorMessage = ''
      try {
        const params = {}
        if (this.typeSearch?.trim()) params.search = this.typeSearch.trim()
        if (this.capacityMin !== '') params.capacity_min = this.capacityMin
        if (this.capacityMax !== '') params.capacity_max = this.capacityMax

        const response = await api.get('/api/reports/buses/by-type/', { params })
        if (!Array.isArray(response.data)) {
          throw new Error('Сервер вернул данные отчета в неожиданном формате.')
        }
        this.busTypes = response.data
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить отчет по автопарку.'
      } finally {
        this.loading = false
      }
    },
  },
  mounted() {
    this.fetchReport()
  },
}
</script>
