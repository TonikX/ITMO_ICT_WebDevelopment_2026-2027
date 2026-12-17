<template>
  <section>
    <div class="page-title">
      <h1 class="text-h5">Сводный отчёт по автопарку</h1>
      <v-text-field v-model="date" label="Дата отчёта" type="date" density="compact" :disabled="loading" @change="load" />
    </div>
    <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка отчёта" />
    <v-alert v-else-if="error" type="error">{{ error }}</v-alert>
    <p v-else-if="!date" class="empty">Выберите дату отчёта.</p>
    <template v-else-if="report">
      <v-divider />
      <v-row class="my-1">
        <v-col cols="6" md="3">
          <div class="text-body-2 text-medium-emphasis">Работает водителей</div>
          <strong class="text-h5">{{ report.driver_count }}</strong>
        </v-col>
        <v-col cols="6" md="3">
          <div class="text-body-2 text-medium-emphasis">Средний возраст, лет</div>
          <strong class="text-h5">{{ report.average_age?.toLocaleString('ru-RU') ?? '—' }}</strong>
        </v-col>
        <v-col cols="6" md="3">
          <div class="text-body-2 text-medium-emphasis">Средний стаж, лет</div>
          <strong class="text-h5">{{ report.average_experience?.toLocaleString('ru-RU') ?? '—' }}</strong>
        </v-col>
        <v-col cols="6" md="3">
          <div class="text-body-2 text-medium-emphasis">Длительность маршрутов, мин</div>
          <strong class="text-h5">{{ report.total_duration_minutes }}</strong>
        </v-col>
      </v-row>
      <v-divider />
      <p v-if="!report.bus_types.length" class="empty">Типы автобусов ещё не добавлены.</p>
      <section v-for="group in report.bus_types" :key="group.type" class="mt-7">
        <h2 class="text-h6">{{ group.type }}</h2>
        <p class="text-body-2 text-medium-emphasis mb-3">Вместимость — {{ group.capacity }} пассажиров · Машин в парке — {{ group.bus_count }}</p>
        <p v-if="!group.routes.length" class="empty">Автобусы этого типа не выходили на линию.</p>
        <v-table v-else>
          <thead>
            <tr>
              <th>Маршрут</th><th>Часы движения</th><th>Интервал, мин</th>
              <th>В пути, мин</th><th>Автобусы</th><th>Водители</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="route in group.routes" :key="route.route_id">
              <td>№ {{ route.route_number }} · {{ route.start_stop }} — {{ route.end_stop }}</td>
              <td>{{ route.opens_at.slice(0, 5) }}–{{ route.closes_at.slice(0, 5) }}</td>
              <td>{{ route.interval_minutes }}</td>
              <td>{{ route.duration_minutes }}</td>
              <td><div v-for="bus in route.buses" :key="bus.bus_id">{{ bus.plate }}</div></td>
              <td><div v-for="driver in route.drivers" :key="driver.employee_number">{{ driver.name }}</div></td>
            </tr>
          </tbody>
        </v-table>
      </section>
    </template>
  </section>
</template>

<script>
import { api, errorMessage } from '@/api'
import { today } from '@/format'

export default {
  data() {
    return { date: today(), report: null, loading: false, error: '' }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.report = null
      this.error = ''
      if (!this.date) return
      this.loading = true
      try {
        const { data } = await api.get('/api/reports/fleet/', { params: { date: this.date } })
        this.report = data
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
