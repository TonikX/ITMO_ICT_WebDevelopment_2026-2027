<template>
  <v-card>
    <v-card-title>Водители и смены маршрута</v-card-title>
    <v-card-text>
      <v-alert v-if="errorMessage" type="error" class="mb-4">
        {{ errorMessage }}
      </v-alert>

      <v-select
        v-model="selectedRouteId"
        :items="availableRoutes"
        item-title="route_number"
        item-value="id"
        label="Маршрут"
        clearable
        :loading="routesLoading"
      />

      <v-progress-linear v-if="loading" indeterminate class="mb-4" />
      <template v-else-if="report">
        <v-card variant="tonal" class="mb-4">
          <v-card-title>
            Маршрут №{{ report.route.route_number }}:
            {{ report.route.start_point }} — {{ report.route.end_point }}
          </v-card-title>
          <v-card-text>
            {{ report.route.movement_start }}–{{ report.route.movement_end }},
            интервал {{ report.route.interval_minutes }} мин.,
            продолжительность {{ report.route.duration_minutes }} мин.
          </v-card-text>
        </v-card>

        <v-alert v-if="!report.drivers.length" type="info" variant="tonal">
          Для этого маршрута пока нет назначенных водителей.
        </v-alert>
        <v-expansion-panels v-else>
          <v-expansion-panel
            v-for="driver in report.drivers"
            :key="driver.id"
            :title="`${driver.surname} ${driver.name} ${driver.patronymic || ''}`.trim()"
            :text="`Телефон: ${driver.phone || 'не указан'} · Класс: ${driver.driver_class?.name || 'не указан'}`"
          >
            <v-expansion-panel-text>
              <v-table v-if="driver.schedules.length">
                <thead>
                  <tr>
                    <th>Дата</th>
                    <th>Смена</th>
                    <th>Автобус</th>
                    <th>Примечание</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(schedule, index) in driver.schedules" :key="`${schedule.work_date}-${index}`">
                    <td>{{ schedule.work_date }}</td>
                    <td>{{ schedule.shift_start }}–{{ schedule.shift_end }}</td>
                    <td>
                      {{ schedule.bus.registration_number }}
                      <span v-if="schedule.bus.bus_type">
                        ({{ schedule.bus.bus_type.type_name }})
                      </span>
                    </td>
                    <td>{{ schedule.note || '—' }}</td>
                  </tr>
                </tbody>
              </v-table>
              <p v-else>Смены не назначены.</p>
            </v-expansion-panel-text>
          </v-expansion-panel>
        </v-expansion-panels>
      </template>
      <v-alert v-else-if="!routesLoading && !availableRoutes.length" type="info" variant="tonal">
        Нет активных маршрутов.
      </v-alert>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '@/api'

export default {
  name: 'RouteDriversReport',
  data() {
    return {
      availableRoutes: [],
      selectedRouteId: null,
      report: null,
      routesLoading: false,
      loading: false,
      errorMessage: '',
    }
  },
  watch: {
    selectedRouteId() {
      this.fetchReport()
    },
  },
  methods: {
    async fetchRoutes() {
      this.routesLoading = true
      this.errorMessage = ''
      try {
        const response = await api.get('/api/routes/')
        if (!Array.isArray(response.data)) {
          throw new Error('Сервер вернул список маршрутов в неожиданном формате.')
        }
        this.availableRoutes = response.data
        if (this.availableRoutes.length) {
          this.selectedRouteId = this.availableRoutes[0].id
        }
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить список маршрутов.'
      } finally {
        this.routesLoading = false
      }
    },
    async fetchReport() {
      this.report = null
      if (!this.selectedRouteId) return

      this.loading = true
      this.errorMessage = ''
      try {
        const response = await api.get(`/api/reports/routes/${this.selectedRouteId}/`)
        this.report = response.data
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить отчет по маршруту.'
      } finally {
        this.loading = false
      }
    },
  },
  mounted() {
    this.fetchRoutes()
  },
}
</script>
