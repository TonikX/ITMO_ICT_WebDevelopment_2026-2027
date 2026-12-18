<template>
  <v-container fluid class="py-6 px-4 px-md-8">
    <v-row align="center" class="mb-4">
      <v-col>
        <h1 class="text-h4 mb-1">Расписание смен</h1>
        <p class="text-body-2 text-medium-emphasis mb-0">
          Назначение водителей и автобусов на маршруты
        </p>
      </v-col>
      <v-col cols="12" sm="auto">
        <v-btn color="primary" block @click="openCreate">Новое назначение</v-btn>
      </v-col>
    </v-row>

    <v-alert
      v-if="errorMessage"
      type="error"
      variant="tonal"
      closable
      class="mb-4"
      @click:close="errorMessage = ''"
    >
      {{ errorMessage }}
    </v-alert>

    <v-card variant="outlined" class="mb-4">
      <v-card-text>
        <v-row align="center">
          <v-col cols="auto">
            <v-btn variant="outlined" aria-label="Предыдущий день" @click="changeDate(-1)">‹</v-btn>
          </v-col>
          <v-col cols="12" sm="5" md="3">
            <v-text-field
              v-model="selectedDate"
              label="Дата графика"
              type="date"
              hide-details
            />
          </v-col>
          <v-col cols="auto">
            <v-btn variant="outlined" aria-label="Следующий день" @click="changeDate(1)">›</v-btn>
          </v-col>
          <v-col cols="auto">
            <v-btn variant="text" @click="selectedDate = today">Сегодня</v-btn>
          </v-col>
          <v-spacer />
          <v-col cols="12" md="auto" class="text-body-2 text-medium-emphasis text-capitalize">
            {{ selectedDateLabel }}
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <v-row class="mb-2">
      <v-col v-for="stat in summary" :key="stat.label" cols="6" md="3">
        <v-card variant="outlined" height="100%">
          <v-card-text>
            <div class="text-body-2 text-medium-emphasis">{{ stat.label }}</div>
            <div class="text-h4 mt-2">{{ stat.value }}</div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <v-card variant="outlined">
      <v-card-title class="d-flex align-center justify-space-between flex-wrap ga-2">
        <span class="text-h6">Назначения на {{ selectedDateLabel }}</span>
        <v-chip size="small" color="primary" variant="tonal">
          {{ schedules.length }} {{ shiftWord }}
        </v-chip>
      </v-card-title>
      <v-divider />

      <v-progress-linear v-if="loading" indeterminate color="primary" />
      <v-card-text v-if="loading" class="text-medium-emphasis">
        Загружаем график и справочники…
      </v-card-text>
      <v-card-text v-else-if="!schedules.length" class="py-8 text-center">
        <div class="text-h6 mb-2">На эту дату назначений пока нет</div>
        <p class="text-body-2 text-medium-emphasis mb-4">
          Добавьте смену, чтобы распределить водителей и автобусы по маршрутам.
        </p>
        <v-btn color="primary" @click="openCreate">Создать назначение</v-btn>
      </v-card-text>

      <v-card-text v-else>
        <v-row>
          <v-col v-for="schedule in sortedSchedules" :key="schedule.id" cols="12">
            <v-card variant="outlined">
              <v-card-text>
                <v-row align="center">
                  <v-col cols="12" md="2">
                    <div class="text-subtitle-1 font-weight-bold">
                      {{ schedule.shift_start.slice(0, 5) }}–{{ schedule.shift_end.slice(0, 5) }}
                    </div>
                    <v-chip size="small" color="primary" variant="tonal" class="mt-1">
                      Маршрут {{ routeFor(schedule.route)?.route_number || `#${schedule.route}` }}
                    </v-chip>
                  </v-col>
                  <v-col cols="12" md="4">
                    <div class="text-body-1 font-weight-medium">
                      {{ routeFor(schedule.route)?.start_point || 'Остановка не указана' }}
                      →
                      {{ routeFor(schedule.route)?.end_point || 'Остановка не указана' }}
                    </div>
                  </v-col>
                  <v-col cols="12" sm="6" md="2">
                    <div class="text-caption text-medium-emphasis">Водитель</div>
                    <div>{{ driverName(schedule.driver) }}</div>
                  </v-col>
                  <v-col cols="12" sm="6" md="2">
                    <div class="text-caption text-medium-emphasis">Автобус</div>
                    <div>{{ busName(schedule.bus) }}</div>
                  </v-col>
                  <v-col cols="12" md="2" class="d-flex flex-wrap justify-md-end ga-1">
                    <v-btn size="small" variant="text" @click="openEdit(schedule, 'edit')">
                      Изменить
                    </v-btn>
                    <v-btn size="small" variant="text" color="primary" @click="openEdit(schedule, 'driver')">
                      Замена водителя
                    </v-btn>
                    <v-btn size="small" variant="text" color="primary" @click="openEdit(schedule, 'bus')">
                      Замена автобуса
                    </v-btn>
                  </v-col>
                  <v-col v-if="schedule.note" cols="12" class="pt-0">
                    <div class="text-body-2 text-medium-emphasis">{{ schedule.note }}</div>
                  </v-col>
                </v-row>
              </v-card-text>
            </v-card>
          </v-col>
        </v-row>
      </v-card-text>
    </v-card>

    <v-dialog v-model="formOpen" max-width="760" scrollable>
      <ScheduleForm
        :schedule="activeSchedule"
        :schedules="schedules"
        :drivers="drivers"
        :buses="buses"
        :bus-types="busTypes"
        :routes="routes"
        :date="selectedDate"
        :action="formAction"
        @saved="handleSaved"
        @cancel="closeForm"
      />
    </v-dialog>
  </v-container>
</template>

<script>
import api from '@/api'
import ScheduleForm from '@/components/ScheduleForm.vue'

function localDateString(date) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function listFromResponse(data, resourceName) {
  const results = Array.isArray(data) ? data : data?.results
  if (!Array.isArray(results)) {
    throw new Error(`Сервер вернул некорректный список: ${resourceName}.`)
  }
  return results
}

export default {
  name: 'Schedules',
  components: { ScheduleForm },
  data() {
    const today = localDateString(new Date())
    return {
      today,
      selectedDate: today,
      schedules: [],
      drivers: [],
      buses: [],
      busTypes: [],
      routes: [],
      loading: false,
      errorMessage: '',
      formOpen: false,
      activeSchedule: null,
      formAction: 'create',
    }
  },
  computed: {
    selectedDateLabel() {
      if (!this.selectedDate) return ''
      const [year, month, day] = this.selectedDate.split('-').map(Number)
      return new Date(year, month - 1, day).toLocaleDateString('ru-RU', {
        weekday: 'long',
        day: 'numeric',
        month: 'long',
        year: 'numeric',
      })
    },
    sortedSchedules() {
      return [...this.schedules].sort((a, b) => a.shift_start.localeCompare(b.shift_start))
    },
    assignedDrivers() {
      return new Set(this.schedules.map((schedule) => schedule.driver)).size
    },
    assignedBuses() {
      return new Set(this.schedules.map((schedule) => schedule.bus)).size
    },
    availableBuses() {
      return Math.max(this.buses.length - this.assignedBuses, 0)
    },
    summary() {
      return [
        { label: 'Смен на день', value: this.schedules.length },
        { label: 'Водителей в графике', value: this.assignedDrivers },
        { label: 'Автобусов на линии', value: this.assignedBuses },
        { label: 'Свободно автобусов', value: this.availableBuses },
      ]
    },
    shiftWord() {
      const count = this.schedules.length
      const lastTwo = count % 100
      const last = count % 10
      if (lastTwo >= 11 && lastTwo <= 14) return 'смен'
      if (last === 1) return 'смена'
      if (last >= 2 && last <= 4) return 'смены'
      return 'смен'
    },
  },
  watch: {
    selectedDate() {
      this.fetchSchedules()
    },
  },
  methods: {
    async fetchSchedules() {
      if (!this.selectedDate) return
      this.loading = true
      this.errorMessage = ''
      try {
        const [scheduleResponse, driverResponse, busResponse, busTypeResponse, routeResponse] = await Promise.all([
          api.get('/api/schedules/', { params: { work_date: this.selectedDate } }),
          api.get('/api/drivers/'),
          api.get('/api/buses/'),
          api.get('/api/bus-types/'),
          api.get('/api/routes/'),
        ])
        this.schedules = listFromResponse(scheduleResponse.data, 'расписание')
        this.drivers = listFromResponse(driverResponse.data, 'водители')
        this.buses = listFromResponse(busResponse.data, 'автобусы')
        this.busTypes = listFromResponse(busTypeResponse.data, 'типы автобусов')
        this.routes = listFromResponse(routeResponse.data, 'маршруты')
      } catch (error) {
        this.errorMessage =
          error.response?.data?.detail ||
          error.message ||
          'Не удалось загрузить расписание.'
      } finally {
        this.loading = false
      }
    },
    changeDate(days) {
      if (!this.selectedDate) return
      const [year, month, day] = this.selectedDate.split('-').map(Number)
      this.selectedDate = localDateString(new Date(year, month - 1, day + days))
    },
    openCreate() {
      this.activeSchedule = null
      this.formAction = 'create'
      this.formOpen = true
    },
    openEdit(schedule, action) {
      this.activeSchedule = { ...schedule }
      this.formAction = action
      this.formOpen = true
    },
    closeForm() {
      this.formOpen = false
      this.activeSchedule = null
    },
    async handleSaved() {
      this.closeForm()
      await this.fetchSchedules()
    },
    routeFor(id) {
      return this.routes.find((route) => String(route.id) === String(id))
    },
    driverName(id) {
      const driver = this.drivers.find((item) => String(item.id) === String(id))
      return driver
        ? [driver.surname, driver.name, driver.patronymic].filter(Boolean).join(' ')
        : `Водитель #${id}`
    },
    busName(id) {
      const bus = this.buses.find((item) => String(item.id) === String(id))
      return bus ? bus.registration_number : `Автобус #${id}`
    },
  },
  mounted() {
    this.fetchSchedules()
  },
}
</script>
