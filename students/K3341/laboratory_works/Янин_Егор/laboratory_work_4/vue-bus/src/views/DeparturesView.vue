<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Выходы автобусов на маршруты</h1>
    <div class="d-flex align-center flex-wrap ga-3 mb-4">
      <v-text-field v-model="date" type="date" label="Дата выхода" max-width="220" hide-details />
      <v-btn variant="outlined" :disabled="!date || loading" @click="load">Обновить</v-btn>
    </div>

    <v-alert v-if="error" type="error" variant="tonal">{{ error }}</v-alert>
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
            <td>{{ routes[row.route] || '#' + row.route }}</td>
            <td>{{ buses[row.bus] || '#' + row.bus }}</td>
            <td>
              <v-chip size="small" :color="statuses[row.status].color">
                {{ statuses[row.status].label }}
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
            Маршрут {{ routes[draft.route] || '#' + draft.route }} ·
            Автобус {{ buses[draft.bus] || '#' + draft.bus }} ·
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

export default {
  name: 'DeparturesView',
  data() {
    return {
      date: new Date().toLocaleDateString('sv-SE'),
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
      routes: {},
      buses: {},
      loading: false,
      error: '',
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
    date: { immediate: true, handler: 'load' },
  },
  methods: {
    pair(row) {
      return row.bus + ':' + row.route
    },
    async load() {
      const id = ++this.requestId
      const date = this.date
      this.rows = []
      this.error = ''
      this.loading = Boolean(date)
      if (!date) return
      try {
        const [statuses, schedules, buses, routes] = await Promise.all([
          api.get('/api/line-statuses/', { params: { service_date: date } }),
          api.get('/api/schedules/', { params: { work_date: date } }),
          api.get('/api/buses/all/'),
          api.get('/api/routes/all/'),
        ])
        if (id !== this.requestId) return
        this.buses = Object.fromEntries(buses.data.map(b => [b.id, b.registration_number]))
        this.routes = Object.fromEntries(routes.data.map(r => [r.id, r.route_number]))

        // У статуса нет ссылки на смену: дополняем только отсутствующие пары за день.
        const rows = [...statuses.data]
        const known = new Set(rows.map(this.pair))
        for (const shift of schedules.data) {
          const key = this.pair(shift)
          if (known.has(key)) continue
          known.add(key)
          rows.push({ bus: shift.bus, route: shift.route, service_date: date, status: 'planned' })
        }
        this.rows = rows
      } catch (error) {
        if (id === this.requestId) {
          this.error = error.response?.data?.detail || 'Не удалось загрузить выходы автобусов.'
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
}
</script>
