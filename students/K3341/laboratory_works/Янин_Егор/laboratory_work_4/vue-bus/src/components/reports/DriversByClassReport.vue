<template>
  <v-card>
    <v-card-title>Количество активных водителей по классам</v-card-title>
    <v-card-text>
      <v-alert v-if="errorMessage" type="error" class="mb-4">
        {{ errorMessage }}
      </v-alert>
      <v-progress-linear v-if="loading" indeterminate />
      <v-alert v-else-if="!driverClasses.length" type="info" variant="tonal">
        Данные о классах водителей отсутствуют.
      </v-alert>
      <v-table v-else>
        <thead>
          <tr>
            <th>ID</th>
            <th>Класс водителя</th>
            <th>Активных водителей</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="driverClass in driverClasses" :key="driverClass.id">
            <td>{{ driverClass.id }}</td>
            <td>{{ driverClass.name }}</td>
            <td>{{ driverClass.active_driver_count }}</td>
          </tr>
        </tbody>
      </v-table>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '@/api'

export default {
  name: 'DriversByClassReport',
  data() {
    return {
      driverClasses: [],
      loading: true,
      errorMessage: '',
    }
  },
  methods: {
    async fetchReport() {
      this.loading = true
      this.errorMessage = ''
      try {
        const response = await api.get('/api/reports/drivers/by-class/')
        if (!Array.isArray(response.data)) {
          throw new Error('Сервер вернул данные отчета в неожиданном формате.')
        }
        this.driverClasses = response.data
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить отчет по классам водителей.'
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
