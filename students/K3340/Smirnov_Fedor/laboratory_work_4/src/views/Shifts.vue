<template>
  <section>
    <div class="page-title">
      <h1 class="text-h5">График смен</h1>
      <v-text-field v-model="date" label="Дата графика" type="date" density="compact"
                    :disabled="!!form || loading" @change="load(false)" />
      <v-btn v-if="!form" color="primary" :disabled="!date || loading || !!error" @click="newShift">Добавить смену</v-btn>
    </div>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-progress-linear v-else-if="loading" indeterminate color="primary" aria-label="Загрузка графика" />
    <p v-else-if="!date" class="empty">Выберите дату графика.</p>
    <ShiftForm v-else-if="form" :record="form" :drivers="drivers" :buses="buses" :routes="routes"
               :absence="absences.find(item => item.schedule === form.schedule_id)"
               @cancel="load" @saved="load" />
    <template v-else>
      <v-table v-if="shifts.length">
        <thead>
          <tr><th>Смена</th><th>Маршрут</th><th>По плану</th><th>Фактически</th><th>Статус</th><th></th></tr>
        </thead>
        <tbody>
          <tr v-for="shift in shifts" :key="shift.schedule_id">
            <td>{{ shift.shift_number }}</td>
            <td><strong>№ {{ routes.find(route => route.route_id === shift.route)?.route_number }}</strong></td>
            <td>{{ name(shift.planned_driver) }}<small>{{ plate(shift.planned_bus) }}</small></td>
            <td v-if="shift.result === 'operated'">
              {{ name(shift.actual_driver) }}<small>{{ plate(shift.actual_bus) }}</small>
            </td>
            <td v-else>—</td>
            <td>
              <v-chip label :color="{ operated: 'green-darken-3', planned: 'primary', cancelled: 'red-darken-3' }[shift.result]">
                {{ results[shift.result] }}
              </v-chip>
            </td>
            <td><v-btn color="primary" variant="text" @click="form = shift">Изменить</v-btn></td>
          </tr>
        </tbody>
      </v-table>
      <p v-else class="empty">На эту дату смен нет.</p>

      <h2 class="text-h6 mt-8 mb-3">Невыходы на линию</h2>
      <v-table v-if="missed.length">
        <thead><tr><th>Смена</th><th>Автобус по плану</th><th>Причина</th><th>Примечание</th></tr></thead>
        <tbody>
          <tr v-for="item in missed" :key="item.absence_id">
            <td>{{ shifts.find(shift => shift.schedule_id === item.schedule)?.shift_number }}</td>
            <td>{{ plate(item.bus) }}</td><td>{{ item.reason_label }}</td><td>{{ item.note || '—' }}</td>
          </tr>
        </tbody>
      </v-table>
      <p v-else class="empty">Невыходов на эту дату нет.</p>
    </template>
  </section>
</template>

<script>
import ShiftForm from '@/components/ShiftForm.vue'
import { api, errorMessage } from '@/api'
import { driverName, today, results } from '@/format'

export default {
  components: { ShiftForm },
  data() {
    return {
      date: today(), results, allShifts: [], absences: [], missed: [],
      drivers: [], routes: [], buses: [], form: null, error: '', loading: false
    }
  },
  mounted() {
    this.load()
  },
  computed: {
    shifts() {
      return this.allShifts.filter(shift => shift.date === this.date)
    }
  },
  methods: {
    name(id) {
      return driverName(this.drivers.find(driver => driver.employee_number === id))
    },
    plate(id) {
      return this.buses.find(bus => bus.bus_id === id)?.plate
    },
    newShift() {
      this.form = { date: this.date, shift_number: 1, result: 'planned' }
    },
    async load(refreshLists = true) {
      this.form = null
      this.error = ''
      if (!this.date) return
      this.loading = true
      try {
        if (refreshLists) {
          this.routes = (await api.get('/api/routes/')).data
          this.buses = (await api.get('/api/buses/')).data
          this.drivers = (await api.get('/api/drivers/')).data
          this.allShifts = (await api.get('/api/shifts/')).data
          this.absences = (await api.get('/api/absences/')).data
        }
        // Если меняется только дата, из API нужен лишь отчёт о невыходах автобусов.
        this.missed = (await api.get('/api/reports/absences/', { params: { date: this.date } })).data
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
