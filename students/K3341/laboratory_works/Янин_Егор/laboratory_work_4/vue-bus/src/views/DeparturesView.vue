<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Выходы автобусов на маршруты</h1>
    <div class="d-flex align-center flex-wrap ga-3 mb-4">
      <v-text-field v-model="date" type="date" label="Дата выхода" max-width="220" hide-details />
      <v-btn variant="outlined" :disabled="!date || loading" @click="load">Обновить</v-btn>
    </div>

    <v-alert v-if="errorMessage" type="error" variant="tonal">{{ errorMessage }}</v-alert>
    <v-progress-linear v-else-if="loading" indeterminate color="primary" />
    <v-card v-else variant="outlined">
      <v-card-text v-if="!rows.length" class="text-center py-8">
        {{ date ? 'На эту дату выходы не запланированы' : 'Выберите дату выхода' }}
      </v-card-text>
      <v-table v-else>
        <thead>
          <tr>
            <th>Маршрут</th>
            <th>Автобус</th>
            <th>Статус</th>
            <th>Отправление</th>
            <th>Причина невыхода</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows" :key="row.id ?? pair(row)">
            <td>{{ routeName(row.route) }}</td>
            <td>{{ busName(row.bus) }}</td>
            <td>
              <v-chip size="small" :color="statuses[row.status]?.color || 'secondary'">
                {{ statuses[row.status]?.label || row.status }}
              </v-chip>
            </td>
            <td>{{ row.actual_departure?.slice(0, 5) || '—' }}</td>
            <td>
              {{ reasons[row.reason] || '—' }}
              <div v-if="row.description" class="text-body-2 text-medium-emphasis">
                {{ row.description }}
              </div>
            </td>
            <td>
              <v-btn variant="text" color="primary" @click="edit(row)">
                {{ row.status === 'planned' ? 'Отметить' : 'Изменить' }}
              </v-btn>
            </td>
          </tr>
        </tbody>
      </v-table>
    </v-card>

    <v-dialog v-model="dialog" max-width="500" :persistent="saving">
      <v-card v-if="draft" title="Регистрация выхода">
        <v-card-text>
          <p class="mb-4">
            Маршрут {{ routeName(draft.route) }} ·
            Автобус {{ busName(draft.bus) }} ·
            {{ draft.service_date.split('-').reverse().join('.') }}
          </p>
          <v-alert v-if="saveError" type="error" class="mb-4">{{ saveError }}</v-alert>
          <v-radio-group v-model="draft.status" inline :disabled="saving">
            <v-radio label="Вышел на маршрут" value="departed" />
            <v-radio label="Невыход" value="not_departed" />
          </v-radio-group>
          <v-text-field
            v-if="draft.status === 'departed'"
            v-model="draft.actual_departure"
            label="Фактическое время отправления"
            type="time"
            :disabled="saving"
          />
          <template v-else>
            <v-select
              v-model="draft.reason"
              label="Причина невыхода"
              :items="Object.keys(reasons).map(value => ({ value, title: reasons[value] }))"
              :disabled="saving"
            />
            <v-textarea
              v-model="draft.description"
              :label="draft.reason === 'other' ? 'Укажите причину' : 'Комментарий'"
              rows="2"
              :disabled="saving"
            />
          </template>
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn :disabled="saving" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" variant="flat" :loading="saving" :disabled="!valid" @click="save">
            Сохранить
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
    <v-snackbar v-model="saved" color="success">Выход сохранён</v-snackbar>
  </v-container>
</template>

<script>
import api from '@/api'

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
  name: 'DeparturesView',
  data() {
    return {
      date: localDateString(new Date()),
      statuses: {
        planned: { label: 'Запланирован', color: 'primary' },
        departed: { label: 'На маршруте', color: 'success' },
        not_departed: { label: 'Невыход', color: 'error' },
      },
      reasons: {
        technical_failure: 'Техническая неисправность',
        driver_absence: 'Отсутствие водителя',
        other: 'Другая причина',
      },
      rows: [],
      routes: [],
      buses: [],
      loading: false,
      errorMessage: '',
      dialog: false,
      draft: null,
      saving: false,
      saved: false,
      saveError: '',
      requestId: 0,
    }
  },
  computed: {
    valid() {
      const row = this.draft
      if (!row) return false
      if (row.status === 'departed') return Boolean(row.actual_departure)
      return Boolean(row.reason && (row.reason !== 'other' || row.description?.trim()))
    },
  },
  watch: {
    date() {
      this.load()
    },
  },
  methods: {
    pair(row) {
      return row.bus + ':' + row.route
    },
    routeName(id) {
      const route = this.routes.find((item) => String(item.id) === String(id))
      return route ? route.route_number : `#${id}`
    },
    busName(id) {
      const bus = this.buses.find((item) => String(item.id) === String(id))
      return bus ? bus.registration_number : `#${id}`
    },
    async load() {
      const id = ++this.requestId
      const date = this.date
      this.rows = []
      this.errorMessage = ''
      this.loading = Boolean(date)
      if (!date) return
      try {
        const [statusResponse, scheduleResponse, busResponse, routeResponse] = await Promise.all([
          api.get('/api/line-statuses/', { params: { service_date: date } }),
          api.get('/api/schedules/', { params: { work_date: date } }),
          api.get('/api/buses/all/'),
          api.get('/api/routes/all/'),
        ])
        if (id !== this.requestId) return
        const rows = listFromResponse(statusResponse.data, 'выходы')
        const schedules = listFromResponse(scheduleResponse.data, 'расписание')
        this.buses = listFromResponse(busResponse.data, 'автобусы')
        this.routes = listFromResponse(routeResponse.data, 'маршруты')

        const known = new Set(rows.map((row) => this.pair(row)))
        for (const shift of schedules) {
          const key = this.pair(shift)
          if (known.has(key)) continue
          known.add(key)
          rows.push({
            bus: shift.bus,
            route: shift.route,
            service_date: date,
            status: 'planned',
          })
        }
        this.rows = rows
      } catch (error) {
        if (id === this.requestId) {
          this.errorMessage =
            error.response?.data?.detail ||
            error.message ||
            'Не удалось загрузить выходы автобусов.'
        }
      } finally {
        if (id === this.requestId) this.loading = false
      }
    },
    edit(row) {
      this.draft = {
        ...row,
        status: row.status === 'planned' ? 'departed' : row.status,
        actual_departure: row.actual_departure?.slice(0, 5) || '',
      }
      this.saveError = ''
      this.dialog = true
    },
    async save() {
      if (!this.valid || this.saving) return
      this.saving = true
      this.saveError = ''
      const row = this.draft
      const departed = row.status === 'departed'
      const payload = {
        status: row.status,
        actual_departure: departed ? row.actual_departure : null,
        reason: departed ? null : row.reason,
        description: departed ? null : row.description?.trim() || null,
      }
      try {
        if (row.id) {
          await api.patch('/api/line-statuses/' + row.id + '/', payload)
        } else {
          await api.post('/api/line-statuses/', {
            ...payload,
            bus: row.bus,
            route: row.route,
            service_date: row.service_date,
          })
        }
        this.dialog = false
        this.saved = true
        await this.load()
      } catch (error) {
        const data = error.response?.data
        this.saveError = data && typeof data === 'object'
          ? Object.values(data).flat().join(' ')
          : 'Не удалось сохранить выход. Повторите попытку.'
      } finally {
        this.saving = false
      }
    },
  },
  mounted() {
    this.load()
  },
}
</script>
