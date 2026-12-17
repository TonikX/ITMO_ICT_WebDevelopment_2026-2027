<template>
  <section>
    <div class="page-title">
      <h1 class="text-h5">Справки</h1>
      <v-select v-if="routes.length" v-model="routeId" label="Маршрут" :items="routes" density="compact"
                :item-title="route => '№ ' + route.route_number" item-value="route_id"
                :disabled="loading" @update:model-value="load" />
    </div>
    <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка справок" />
    <v-alert v-else-if="error" type="error">{{ error }}</v-alert>
    <template v-else>
      <h2 class="text-h6 mb-3">График водителей на маршруте</h2>
      <v-table v-if="drivers.length">
        <thead><tr><th>Водитель</th><th>Дата и номер смены</th></tr></thead>
        <tbody>
          <tr v-for="driver in drivers" :key="driver.employee_number">
            <td>{{ driver.last_name }} {{ driver.first_name }}</td>
            <td>
              <div v-for="shift in driver.shifts" :key="shift.schedule_id">
                {{ shift.date.split('-').reverse().join('.') }} · смена {{ shift.shift_number }}
              </div>
              <span v-if="!driver.shifts.length">Нет смен</span>
            </td>
          </tr>
        </tbody>
      </v-table>
      <p v-else class="empty">{{ routes.length ? 'На маршруте нет водителей.' : 'Нет маршрутов.' }}</p>

      <v-row class="mt-5">
        <v-col cols="12" md="7">
          <h2 class="text-h6 mb-3">Часы движения по всем маршрутам</h2>
          <v-table v-if="routes.length">
            <thead><tr><th>Маршрут</th><th>Начало</th><th>Окончание</th></tr></thead>
            <tbody>
              <tr v-for="route in routes" :key="route.route_id">
                <td>№ {{ route.route_number }}</td>
                <td>{{ route.opens_at.slice(0, 5) }}</td>
                <td>{{ route.closes_at.slice(0, 5) }}</td>
              </tr>
            </tbody>
          </v-table>
          <p class="mt-3">Суммарное время в пути по всем маршрутам — {{ duration }} мин.</p>
        </v-col>
        <v-col cols="12" md="5">
          <h2 class="text-h6 mb-3">Водители по классам на сегодня</h2>
          <v-table v-if="classes.length">
            <thead><tr><th>Класс</th><th>Работает водителей</th></tr></thead>
            <tbody>
              <tr v-for="item in classes" :key="item.class_number">
                <td>{{ item.class_number }}</td><td>{{ item.drivers }}</td>
              </tr>
            </tbody>
          </v-table>
          <p v-else class="empty">Классы водителей ещё не добавлены.</p>
        </v-col>
      </v-row>
    </template>
  </section>
</template>

<script>
import { api, errorMessage } from '@/api'

export default {
  data() {
    return { routes: [], routeId: null, drivers: [], classes: [], duration: 0, loading: false, error: '' }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.loading = true
      this.error = ''
      try {
        // При смене маршрута обновляем только график водителей.
        if (!this.routeId) {
          this.duration = (await api.get('/api/reports/route-duration/')).data.total_duration_minutes
          this.classes = (await api.get('/api/reports/driver-classes/')).data
          this.routes = (await api.get('/api/reports/route-hours/')).data
          this.routeId = this.routes[0]?.route_id
        }
        if (this.routeId) {
          this.drivers = (await api.get('/api/routes/' + this.routeId + '/drivers/')).data
        }
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
