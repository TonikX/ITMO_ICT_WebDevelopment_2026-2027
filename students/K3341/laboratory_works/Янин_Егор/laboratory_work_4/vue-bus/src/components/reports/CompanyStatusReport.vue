<template>
  <v-card>
    <v-card-title>Сводный отчет о состоянии предприятия</v-card-title>
    <v-card-text>
      <v-row align="center">
        <v-col cols="12" sm="6" md="4">
          <v-text-field
            v-model="selectedDate"
            label="Дата отчета"
            type="date"
            :disabled="loading"
          />
        </v-col>
        <v-col cols="12" sm="6" md="3">
          <v-btn
            color="primary"
            :loading="loading"
            :disabled="!selectedDate"
            @click="loadReport"
          >
            Сформировать отчет
          </v-btn>
        </v-col>
      </v-row>

      <v-alert v-if="errorMessage" type="error" class="mb-4">
        {{ errorMessage }}
      </v-alert>
      <v-progress-linear v-if="loading" indeterminate class="mb-4" />

      <template v-if="reportDate && !loading && !errorMessage">
        <h2 class="text-h6 mb-3">Состояние на {{ reportDate }}</h2>
        <v-row class="mb-4">
          <v-col cols="12" sm="6" md="3">
            <v-card variant="tonal" class="h-100">
              <v-card-title>Автобусы на маршрутах</v-card-title>
              <v-card-text class="text-h4">{{ summary.busCount }}</v-card-text>
            </v-card>
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <v-card variant="tonal" class="h-100">
              <v-card-title>Маршруты</v-card-title>
              <v-card-text class="text-h4">{{ summary.routeCount }}</v-card-text>
            </v-card>
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <v-card variant="tonal" class="h-100">
              <v-card-title>Водители</v-card-title>
              <v-card-text class="text-h4">{{ summary.driverCount }}</v-card-text>
            </v-card>
          </v-col>
          <v-col cols="12" sm="6" md="3">
            <v-card variant="tonal" class="h-100">
              <v-card-title>Средний возраст / стаж</v-card-title>
              <v-card-text>
                {{ formatYears(summary.averageAge) }} /
                {{ formatYears(summary.averageExperience) }}
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>

        <v-alert v-if="!busTypes.length" type="info" variant="tonal">
          Типы автобусов не найдены.
        </v-alert>
        <v-expansion-panels v-else>
          <v-expansion-panel
            v-for="busType in busTypes"
            :key="busType.id"
            :title="`${busType.type_name} · ${busType.capacity} мест · ${busType.busCount} автобусов на маршрутах`"
          >
            <v-expansion-panel-text>
              <v-row class="mb-3">
                <v-col cols="12" sm="6" md="3">
                  <v-card variant="tonal">
                    <v-card-title>Маршрутов</v-card-title>
                    <v-card-text>{{ busType.routes.length }}</v-card-text>
                  </v-card>
                </v-col>
                <v-col cols="12" sm="6" md="3">
                  <v-card variant="tonal">
                    <v-card-title>Водителей</v-card-title>
                    <v-card-text>{{ busType.driverCount }}</v-card-text>
                  </v-card>
                </v-col>
                <v-col cols="12" sm="6" md="3">
                  <v-card variant="tonal">
                    <v-card-title>Средний возраст</v-card-title>
                    <v-card-text>{{ formatYears(busType.averageAge) }}</v-card-text>
                  </v-card>
                </v-col>
                <v-col cols="12" sm="6" md="3">
                  <v-card variant="tonal">
                    <v-card-title>Средний стаж</v-card-title>
                    <v-card-text>{{ formatYears(busType.averageExperience) }}</v-card-text>
                  </v-card>
                </v-col>
              </v-row>

              <v-alert v-if="!busType.routes.length" type="info" variant="tonal">
                На выбранную дату автобусы этого типа не назначены на маршруты.
              </v-alert>
              <v-card
                v-for="route in busType.routes"
                :key="route.id"
                variant="outlined"
                class="mb-4"
              >
                <v-card-title>
                  Маршрут №{{ route.route_number }}:
                  {{ route.start_point }} — {{ route.end_point }}
                </v-card-title>
                <v-card-subtitle>
                  Движение {{ route.movement_start }}–{{ route.movement_end }} ·
                  интервал {{ route.interval_minutes }} мин. ·
                  продолжительность {{ route.duration_minutes }} мин.
                </v-card-subtitle>
                <v-card-text>
                  <v-row>
                    <v-col cols="12" md="6">
                      <h3 class="text-subtitle-1 font-weight-bold">
                        Автобусы ({{ route.buses.length }})
                      </h3>
                      <v-list v-if="route.buses.length" density="compact">
                        <v-list-item
                          v-for="bus in route.buses"
                          :key="bus.id"
                          :title="bus.registration_number"
                          :subtitle="`${busType.type_name}, ${busType.capacity} мест`"
                        />
                      </v-list>
                      <p v-else>Автобусы не назначены.</p>
                    </v-col>
                    <v-col cols="12" md="6">
                      <h3 class="text-subtitle-1 font-weight-bold">
                        Водители ({{ route.drivers.length }})
                      </h3>
                      <v-list v-if="route.drivers.length" density="compact">
                        <v-list-item
                          v-for="driver in route.drivers"
                          :key="driver.id"
                          :title="driverFullName(driver)"
                          :subtitle="driverSummary(driver)"
                        />
                      </v-list>
                      <p v-else>Водители не назначены.</p>
                      <p class="mt-2">
                        Средний возраст: {{ formatYears(route.averageAge) }};
                        средний стаж: {{ formatYears(route.averageExperience) }}.
                      </p>
                    </v-col>
                  </v-row>
                </v-card-text>
              </v-card>
            </v-expansion-panel-text>
          </v-expansion-panel>
        </v-expansion-panels>
      </template>
    </v-card-text>
  </v-card>
</template>

<script>
import api from '@/api'

function localDateString(date) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function yearsAtDate(startDate, endDate) {
  if (!startDate || !endDate) return null
  const [startYear, startMonth, startDay] = startDate.split('-').map(Number)
  const [endYear, endMonth, endDay] = endDate.split('-').map(Number)
  if (![startYear, startMonth, startDay, endYear, endMonth, endDay].every(Number.isInteger)) {
    return null
  }

  let years = endYear - startYear
  if (endMonth < startMonth || (endMonth === startMonth && endDay < startDay)) {
    years -= 1
  }
  return years >= 0 ? years : null
}

function averageDriverYears(drivers, field, date) {
  const values = drivers
    .map((driver) => yearsAtDate(driver[field], date))
    .filter((years) => years !== null)
  if (!values.length) return null
  return values.reduce((total, years) => total + years, 0) / values.length
}

export default {
  name: 'CompanyStatusReport',
  data() {
    const today = localDateString(new Date())
    return {
      today,
      selectedDate: today,
      reportDate: '',
      busTypes: [],
      summary: {
        busCount: 0,
        routeCount: 0,
        driverCount: 0,
        averageAge: null,
        averageExperience: null,
      },
      loading: false,
      errorMessage: '',
    }
  },
  methods: {
    async loadReport() {
      if (!this.selectedDate) return

      const reportDate = this.selectedDate
      this.loading = true
      this.errorMessage = ''
      this.reportDate = ''
      try {
        const [schedulesResponse, busTypesResponse, busesResponse, routesResponse, driversResponse] =
          await Promise.all([
            api.get('/api/schedules/', { params: { work_date: reportDate } }),
            api.get('/api/bus-types/'),
            api.get('/api/buses/all/'),
            api.get('/api/routes/all/'),
            api.get('/api/drivers/all/'),
          ])

        const responses = [
          schedulesResponse,
          busTypesResponse,
          busesResponse,
          routesResponse,
          driversResponse,
        ]
        if (!responses.every(({ data }) => Array.isArray(data))) {
          throw new Error('Сервер вернул данные в неожиданном формате.')
        }

        const busesById = new Map(busesResponse.data.map((bus) => [String(bus.id), bus]))
        const routesById = new Map(routesResponse.data.map((route) => [String(route.id), route]))
        const driversById = new Map(driversResponse.data.map((driver) => [String(driver.id), driver]))
        const busTypesById = new Map(busTypesResponse.data.map((busType) => [String(busType.id), busType]))

        for (const schedule of schedulesResponse.data) {
          const bus = busesById.get(String(schedule.bus))
          const route = routesById.get(String(schedule.route))
          const driver = driversById.get(String(schedule.driver))
          if (!bus || !route || !driver || !busTypesById.has(String(bus.bus_type))) {
            throw new Error('В расписании обнаружена ссылка на отсутствующую сущность.')
          }
        }

        const typeGroups = new Map(busTypesResponse.data.map((busType) => [
          String(busType.id),
          {
            ...busType,
            busesById: new Map(),
            driversById: new Map(),
            routesById: new Map(),
          },
        ]))

        for (const schedule of schedulesResponse.data) {
          const bus = busesById.get(String(schedule.bus))
          const route = routesById.get(String(schedule.route))
          const driver = driversById.get(String(schedule.driver))
          const group = typeGroups.get(String(bus.bus_type))
          let routeGroup = group.routesById.get(String(route.id))
          if (!routeGroup) {
            routeGroup = {
              ...route,
              busesById: new Map(),
              driversById: new Map(),
            }
            group.routesById.set(String(route.id), routeGroup)
          }

          group.busesById.set(String(bus.id), bus)
          group.driversById.set(String(driver.id), driver)
          routeGroup.busesById.set(String(bus.id), bus)
          routeGroup.driversById.set(String(driver.id), driver)
        }

        this.busTypes = Array.from(typeGroups.values()).map((group) => {
          const drivers = Array.from(group.driversById.values())
          const routes = Array.from(group.routesById.values()).map((route) => {
            const routeDrivers = Array.from(route.driversById.values())
            return {
              ...route,
              buses: Array.from(route.busesById.values()),
              drivers: routeDrivers,
              averageAge: averageDriverYears(routeDrivers, 'birth_date', reportDate),
              averageExperience: averageDriverYears(routeDrivers, 'hire_date', reportDate),
            }
          })
          return {
            ...group,
            busCount: group.busesById.size,
            driverCount: drivers.length,
            averageAge: averageDriverYears(drivers, 'birth_date', reportDate),
            averageExperience: averageDriverYears(drivers, 'hire_date', reportDate),
            routes,
          }
        })

        const uniqueBuses = new Map()
        const uniqueRoutes = new Map()
        const uniqueDrivers = new Map()
        for (const group of typeGroups.values()) {
          for (const [id, bus] of group.busesById) uniqueBuses.set(id, bus)
          for (const [id, route] of group.routesById) uniqueRoutes.set(id, route)
          for (const [id, driver] of group.driversById) uniqueDrivers.set(id, driver)
        }

        this.summary = {
          busCount: uniqueBuses.size,
          routeCount: uniqueRoutes.size,
          driverCount: uniqueDrivers.size,
          averageAge: averageDriverYears(
            Array.from(uniqueDrivers.values()),
            'birth_date',
            reportDate
          ),
          averageExperience: averageDriverYears(
            Array.from(uniqueDrivers.values()),
            'hire_date',
            reportDate
          ),
        }
        this.reportDate = reportDate
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось сформировать сводный отчет.'
      } finally {
        this.loading = false
      }
    },
    formatYears(value) {
      return value === null ? '—' : `${value.toFixed(1)} лет`
    },
    driverFullName(driver) {
      return [driver.surname, driver.name, driver.patronymic].filter(Boolean).join(' ')
    },
    driverSummary(driver) {
      const age = yearsAtDate(driver.birth_date, this.reportDate)
      const experience = yearsAtDate(driver.hire_date, this.reportDate)
      const details = []
      if (driver.phone) details.push(driver.phone)
      details.push(`Возраст: ${age === null ? '—' : `${age} лет`}`)
      details.push(`Стаж: ${experience === null ? '—' : `${experience} лет`}`)
      return details.join(' · ')
    },
  },
  mounted() {
    this.loadReport()
  },
}
</script>
