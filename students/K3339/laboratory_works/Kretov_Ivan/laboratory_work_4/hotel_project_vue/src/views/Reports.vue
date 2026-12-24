<template>
  <h1>Отчёты</h1>
  <v-card class="pa-5">
    <v-select v-model="quarter" label="Квартал текущего года" :items="[1, 2, 3, 4]"
              :disabled="loading" @update:model-value="fetchReport" />
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-progress-linear v-else-if="loading" indeterminate />
    <div v-else-if="report">
      <p>С {{ report.period.date_from }} по {{ report.period.date_to }}</p>
      <h2 class="mt-2">Доход за квартал: {{ report.total_revenue }} ₽</h2>
      <v-table>
        <thead><tr><th>Номер</th><th>Гостей</th><th>Доход, ₽</th></tr></thead>
        <tbody>
          <tr v-for="room in rooms" :key="room.id">
            <td>{{ room.room_number }}</td>
            <td>{{ report.clients_per_room.find(item => item.room_id === room.id)?.clients || 0 }}</td>
            <td>{{ report.revenue_per_room.find(item => item.room_id === room.id)?.revenue || 0 }}</td>
          </tr>
        </tbody>
      </v-table>
      <h2 class="mt-6">Номера по этажам</h2>
      <p v-for="floor in report.rooms_per_floor" :key="floor.floor_id">
        Этаж {{ floor.floor_number }}: {{ floor.rooms }} шт.
      </p>
    </div>
  </v-card>
</template>

<script>
import api, { errorText } from '@/api'

export default {
  data() {
    return {
      quarter: Math.floor(new Date().getMonth() / 3) + 1,
      rooms: [], report: null, error: '', loading: false
    }
  },
  methods: {
    async fetchReport() {
      this.loading = true
      this.error = ''
      try {
        this.rooms = (await api.get('rooms/')).data
        const response = await api.get('reports/quarter/', { params: { quarter: this.quarter } })
        this.report = response.data
      } catch (e) {
        this.error = errorText(e)
      } finally {
        this.loading = false
      }
    }
  },
  mounted() {
    this.fetchReport()
  }
}
</script>
