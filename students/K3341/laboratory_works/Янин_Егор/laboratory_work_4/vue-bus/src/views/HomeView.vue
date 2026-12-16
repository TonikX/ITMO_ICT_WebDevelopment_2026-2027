<template>
  <v-container class="py-8">
    <v-row align="center" class="mb-4">
      <v-col>
        <h1 class="text-h4">Состояние автопарка</h1>
      </v-col>
      <v-col cols="auto">
        <v-btn color="primary" :loading="loading" :disabled="loading" @click="fetchStats">
          Обновить
        </v-btn>
      </v-col>
    </v-row>

    <v-progress-linear v-if="loading" indeterminate color="primary" />
    <v-alert v-else-if="error" type="error" variant="tonal">
      {{ error }}
    </v-alert>

    <v-row v-else>
      <v-col v-for="metric in metrics" :key="metric.label" cols="12" sm="4">
        <v-card class="h-100" variant="tonal">
          <v-card-title>{{ metric.label }}</v-card-title>
          <v-card-text class="text-h3 font-weight-bold">
            {{ metric.value }}
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>

<script>
import api from '@/api'

export default {
  name: 'HomeView',
  data() {
    return {
      loading: true,
      error: null,
      stats: {
        activeBuses: 0,
        activeDrivers: 0,
        activeRoutes: 0,
      },
    }
  },
  computed: {
    metrics() {
      return [
        { label: 'Активные автобусы', value: this.stats.activeBuses },
        { label: 'Активные водители', value: this.stats.activeDrivers },
        { label: 'Действующие маршруты', value: this.stats.activeRoutes },
      ]
    },
  },
  methods: {
    async fetchStats() {
      this.loading = true
      this.error = null

      try {
        const [busesResponse, driversResponse, routesResponse] = await Promise.all([
          api.get('/api/buses/'),
          api.get('/api/drivers/'),
          api.get('/api/routes/'),
        ])

        const lists = [
          busesResponse.data,
          driversResponse.data,
          routesResponse.data,
        ]
        if (!lists.every(Array.isArray)) {
          throw new Error('Сервер вернул данные в неожиданном формате.')
        }

        this.stats = {
          activeBuses: busesResponse.data.length,
          activeDrivers: driversResponse.data.length,
          activeRoutes: routesResponse.data.length,
        }
      } catch (error) {
        this.error =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить данные автопарка.'
      } finally {
        this.loading = false
      }
    },
  },
  mounted() {
    this.fetchStats()
  },
}
</script>
