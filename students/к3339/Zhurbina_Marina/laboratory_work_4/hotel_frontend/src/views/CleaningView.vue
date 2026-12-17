<template>
  <v-container>
    <h1 class="text-h5 mb-4">Уборки</h1>

    <v-alert v-if="error" type="error" :text="error" class="mb-4" />

    <v-card title="Расписание уборки" class="mb-6">
      <v-card-text>
        <p class="text-body-2">Нажмите на ячейку, чтобы назначить или изменить этаж.</p>
        <v-table density="compact">
          <thead>
            <tr>
              <th>Служащий</th>
              <th v-for="day in weekdayItems" :key="day.value">{{ day.title }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="employee in employees" :key="employee.id">
              <td>{{ fullName(employee) }}</td>
              <td
                v-for="day in weekdayItems"
                :key="day.value"
                class="text-center cell"
                @click="openCell(employee.id, day.value)"
              >
                {{ cellFloor(employee.id, day.value) }}
              </td>
            </tr>
          </tbody>
        </v-table>
      </v-card-text>
    </v-card>

    <v-card title="Журнал уборок" class="mb-6">
      <v-card-text>
        <div class="d-flex mb-4 align-center">
          <v-text-field
            v-model="logFilterDate"
            label="Дата"
            type="date"
            density="compact"
            hide-details
            max-width="180px"
            class="mr-4"
          />
          <v-select
            v-model="logFilterRoom"
            :items="roomItems"
            item-title="title"
            item-value="value"
            label="Номер"
            clearable
            density="compact"
            hide-details
            max-width="180px"
            class="mr-4"
          />
          <v-select
            v-model="logFilterEmployee"
            :items="employeeItems"
            item-title="title"
            item-value="value"
            label="Служащий"
            clearable
            density="compact"
            hide-details
            max-width="220px"
            class="mr-4"
          />
          <v-spacer />
          <v-btn color="primary" @click="openLogCreate">Добавить запись</v-btn>
        </div>

        <v-table>
          <thead>
            <tr>
              <th>Номер</th>
              <th>Дата</th>
              <th>Служащий</th>
              <th>Результат</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in filteredLogs" :key="log.id">
              <td>{{ roomNumber(log.room) }}</td>
              <td>{{ formatDate(log.cleaning_date) }}</td>
              <td>{{ employeeName(log.employee) }}</td>
              <td>
                <v-chip :color="resultColors[log.result]" size="small">
                  {{ resultTitles[log.result] || log.result }}
                </v-chip>
              </td>
            </tr>
            <tr v-if="!filteredLogs.length">
              <td colspan="4">Записей нет</td>
            </tr>
          </tbody>
        </v-table>
      </v-card-text>
    </v-card>

    <v-card title="Кто убирал номер клиента?" class="mb-6" max-width="640">
      <v-card-text>
        <v-select
          v-model="cleanerForm.client"
          :items="clientItems"
          item-title="title"
          item-value="value"
          label="Клиент"
          density="compact"
        />
        <v-select
          v-model="cleanerForm.weekday"
          :items="weekdayItems"
          item-title="title"
          item-value="value"
          label="День недели"
          density="compact"
        />
        <v-btn
          color="primary"
          variant="tonal"
          class="mt-2"
          :disabled="cleanerLoading"
          @click="runCleanerQuery"
        >
          Запросить
        </v-btn>
        <v-alert v-if="cleanerError" type="error" :text="cleanerError" class="mt-2" />
        <div v-if="cleanerResult" class="mt-2">
          <p>
            {{ fullName(cleanerResult.client) }} живёт в номере
            {{ cleanerResult.room.room_number }} (этаж {{ cleanerResult.floor }}),
            день недели: {{ weekdayTitles[cleanerResult.weekday] }}
          </p>
          <p v-if="cleanerResult.cleaners.length">
            Убирают: {{ cleanerResult.cleaners.map((c) => fullName(c.employee)).join(', ') }}
          </p>
          <p v-else>На этот день уборка не назначена.</p>
        </div>
      </v-card-text>
    </v-card>

    <v-dialog v-model="cellDialog" max-width="420">
      <v-card :title="cellTitle">
        <v-card-text>
          <v-text-field v-model="cellFloorValue" label="Этаж" type="number" />
          <v-alert v-if="cellError" type="error" :text="cellError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-btn
            v-if="cellEntry"
            color="error"
            variant="text"
            :disabled="saving"
            @click="clearCell"
          >
            Убрать назначение
          </v-btn>
          <v-spacer />
          <v-btn variant="text" @click="cellDialog = false">Отмена</v-btn>
          <v-btn color="primary" :disabled="saving" @click="saveCell">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="logDialog" max-width="480">
      <v-card title="Новая запись журнала">
        <v-card-text>
          <v-select
            v-model="logForm.room"
            :items="roomItems"
            item-title="title"
            item-value="value"
            label="Номер"
            density="compact"
          />
          <v-select
            v-model="logForm.employee"
            :items="employeeItems"
            item-title="title"
            item-value="value"
            label="Служащий"
            density="compact"
          />
          <v-text-field v-model="logForm.cleaning_date" label="Дата уборки" type="date" />
          <v-select
            v-model="logForm.result"
            :items="resultItems"
            item-title="title"
            item-value="value"
            label="Результат"
            density="compact"
          />
          <v-alert v-if="logError" type="error" :text="logError" class="mt-2" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="logDialog = false">Отмена</v-btn>
          <v-btn color="primary" :disabled="saving" @click="saveLog">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script>
import http from '@/api/http'
import { errorText } from '@/api/errors'

export default {
  name: 'CleaningView',
  data() {
    return {
      schedules: [],
      employees: [],
      rooms: [],
      clients: [],
      logs: [],
      weekdayItems: [
        { title: 'Пн', value: 1 },
        { title: 'Вт', value: 2 },
        { title: 'Ср', value: 3 },
        { title: 'Чт', value: 4 },
        { title: 'Пт', value: 5 },
        { title: 'Сб', value: 6 },
        { title: 'Вс', value: 7 }
      ],
      weekdayTitles: {
        1: 'понедельник',
        2: 'вторник',
        3: 'среда',
        4: 'четверг',
        5: 'пятница',
        6: 'суббота',
        7: 'воскресенье'
      },
      resultItems: [
        { title: 'Выполнена', value: 'done' },
        { title: 'Требует внимания', value: 'attention' },
        { title: 'Замечание', value: 'issue' }
      ],
      resultTitles: {
        done: 'Выполнена',
        attention: 'Требует внимания',
        issue: 'Замечание'
      },
      resultColors: {
        done: 'green',
        attention: 'orange',
        issue: 'red'
      },
      logFilterDate: '',
      logFilterRoom: null,
      logFilterEmployee: null,
      cellDialog: false,
      cellEmployeeId: null,
      cellWeekday: null,
      cellFloorValue: '',
      cellError: '',
      logDialog: false,
      logForm: {},
      logError: '',
      cleanerForm: { client: null, weekday: null },
      cleanerResult: null,
      cleanerError: '',
      cleanerLoading: false,
      error: '',
      saving: false
    }
  },
  computed: {
    roomItems() {
      return this.rooms.map((r) => ({
        title: `${r.room_number} (${r.floor} этаж)`,
        value: r.id
      }))
    },
    employeeItems() {
      return this.employees.map((e) => ({ title: this.fullName(e), value: e.id }))
    },
    clientItems() {
      return this.clients.map((c) => ({
        title: `${this.fullName(c)} (${c.city})`,
        value: c.id
      }))
    },
    scheduleMatrix() {
      const matrix = {}
      for (const employee of this.employees) {
        matrix[employee.id] = {}
      }
      for (const entry of this.schedules) {
        if (matrix[entry.employee]) {
          matrix[entry.employee][entry.weekday] = entry
        }
      }
      return matrix
    },
    cellEntry() {
      if (this.cellEmployeeId === null || this.cellWeekday === null) return null
      return this.scheduleMatrix[this.cellEmployeeId]?.[this.cellWeekday] || null
    },
    cellTitle() {
      const employee = this.employees.find((e) => e.id === this.cellEmployeeId)
      const name = employee ? this.fullName(employee) : ''
      return `${name} — ${this.weekdayTitles[this.cellWeekday]}`
    },
    filteredLogs() {
      return this.logs.filter(
        (log) =>
          (!this.logFilterDate || log.cleaning_date === this.logFilterDate) &&
          (this.logFilterRoom === null || log.room === this.logFilterRoom) &&
          (this.logFilterEmployee === null || log.employee === this.logFilterEmployee)
      )
    }
  },
  methods: {
    fullName(person) {
      if (!person) return ''
      return [person.last_name, person.first_name, person.middle_name]
        .filter(Boolean)
        .join(' ')
    },
    employeeName(id) {
      return this.fullName(this.employees.find((e) => e.id === id))
    },
    roomNumber(id) {
      const room = this.rooms.find((r) => r.id === id)
      return room ? room.room_number : id
    },
    formatDate(value) {
      return value ? value.split('-').reverse().join('.') : '—'
    },
    todayIso() {
      const d = new Date()
      const mm = String(d.getMonth() + 1).padStart(2, '0')
      const dd = String(d.getDate()).padStart(2, '0')
      return `${d.getFullYear()}-${mm}-${dd}`
    },
    cellFloor(employeeId, weekday) {
      const entry = this.scheduleMatrix[employeeId]?.[weekday]
      return entry ? entry.floor : '—'
    },
    async fetchData() {
      try {
        const [scheduleRes, employeeRes, roomRes, clientRes, logRes] = await Promise.all([
          http.get('/api/cleaning-schedule/'),
          http.get('/api/employees/'),
          http.get('/api/rooms/'),
          http.get('/api/clients/'),
          http.get('/api/cleaning-logs/')
        ])
        this.schedules = scheduleRes.data
        this.employees = employeeRes.data
        this.rooms = roomRes.data
        this.clients = clientRes.data
        this.logs = logRes.data
      } catch (e) {
        this.error = errorText(e)
      }
    },
    openCell(employeeId, weekday) {
      this.cellEmployeeId = employeeId
      this.cellWeekday = weekday
      const entry = this.scheduleMatrix[employeeId]?.[weekday]
      this.cellFloorValue = entry ? String(entry.floor) : ''
      this.cellError = ''
      this.cellDialog = true
    },
    async saveCell() {
      if (this.saving) return
      this.saving = true
      this.cellError = ''
      const payload = {
        employee: this.cellEmployeeId,
        weekday: this.cellWeekday,
        floor: this.cellFloorValue
      }
      try {
        if (this.cellEntry) {
          await http.patch(`/api/cleaning-schedule/${this.cellEntry.id}/`, payload)
        } else {
          await http.post('/api/cleaning-schedule/', payload)
        }
        this.cellDialog = false
        const response = await http.get('/api/cleaning-schedule/')
        this.schedules = response.data
      } catch (e) {
        this.cellError = errorText(e)
      } finally {
        this.saving = false
      }
    },
    async clearCell() {
      if (this.saving || !this.cellEntry) return
      this.saving = true
      this.cellError = ''
      try {
        await http.delete(`/api/cleaning-schedule/${this.cellEntry.id}/`)
        this.cellDialog = false
        const response = await http.get('/api/cleaning-schedule/')
        this.schedules = response.data
      } catch (e) {
        this.cellError = errorText(e)
      } finally {
        this.saving = false
      }
    },
    openLogCreate() {
      this.logForm = {
        room: null,
        employee: null,
        cleaning_date: this.todayIso(),
        result: 'done'
      }
      this.logError = ''
      this.logDialog = true
    },
    async saveLog() {
      if (this.saving) return
      this.saving = true
      this.logError = ''
      try {
        await http.post('/api/cleaning-logs/', {
          room: this.logForm.room,
          employee: this.logForm.employee,
          cleaning_date: this.logForm.cleaning_date,
          result: this.logForm.result
        })
        this.logDialog = false
        const response = await http.get('/api/cleaning-logs/')
        this.logs = response.data
      } catch (e) {
        this.logError = errorText(e)
      } finally {
        this.saving = false
      }
    },
    async runCleanerQuery() {
      if (this.cleanerLoading) return
      this.cleanerLoading = true
      this.cleanerResult = null
      this.cleanerError = ''
      try {
        const response = await http.get('/api/queries/cleaner/', {
          params: {
            client_id: this.cleanerForm.client,
            weekday: this.cleanerForm.weekday
          }
        })
        this.cleanerResult = response.data
      } catch (e) {
        this.cleanerError = errorText(e)
      } finally {
        this.cleanerLoading = false
      }
    }
  },
  mounted() {
    this.fetchData()
  }
}
</script>

<style scoped>
.cell {
  cursor: pointer;
}

.cell:hover {
  background-color: #f5f5f5;
}
</style>
