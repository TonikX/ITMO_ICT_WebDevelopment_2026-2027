<template>
  <v-card>
    <v-card-title>Движение маршрутов</v-card-title>
    <v-card-text>
      <v-alert v-if="errorMessage" type="error" class="mb-4">
        {{ errorMessage }}
      </v-alert>

      <v-row align="center">
        <v-col cols="12" md="4">
          <v-text-field
            v-model="routeNumber"
            label="Номер маршрута"
            clearable
          />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field
            v-model="movementStartAfter"
            label="Начало движения после"
            type="time"
          />
        </v-col>
        <v-col cols="12" md="3">
          <v-text-field
            v-model="movementEndBefore"
            label="Окончание движения до"
            type="time"
          />
        </v-col>
        <v-col cols="12" md="2">
          <v-btn color="primary" :loading="loading" @click="fetchReport">
            Применить
          </v-btn>
        </v-col>
      </v-row>

      <v-progress-linear v-if="loading" indeterminate class="mb-4" />
      <v-alert v-else-if="!routes.length" type="info" variant="tonal">
        Нет маршрутов, соответствующих фильтрам.
      </v-alert>
      <v-table v-else>
        <thead>
          <tr>
            <th>Маршрут</th>
            <th>Начало движения</th>
            <th>Окончание движения</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="route in routes" :key="route.id">
            <td>{{ route.route_number }}</td>
            <td>{{ route.movement_start }}</td>
            <td>{{ route.movement_end }}</td>
          </tr>
        </tbody>
      </v-table>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '@/api'

export default {
  name: 'RouteMovementReport',
  data() {
    return {
      routes: [],
      routeNumber: '',
      movementStartAfter: '',
      movementEndBefore: '',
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
        if (this.routeNumber?.trim()) params.search = this.routeNumber.trim()
        if (this.movementStartAfter) params.movement_start_after = this.movementStartAfter
        if (this.movementEndBefore) params.movement_end_before = this.movementEndBefore

        const response = await api.get('/api/reports/routes/', { params })
        if (!Array.isArray(response.data)) {
          throw new Error('Сервер вернул данные отчета в неожиданном формате.')
        }
        this.routes = response.data
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить отчет о движении маршрутов.'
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
