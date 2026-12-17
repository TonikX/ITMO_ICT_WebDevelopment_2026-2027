# Контроль выходов

Добавление новых выходов происходит в разделе "Расписание", после чего он переходит в статус запланированного. В разделе выходы можно отметить актуальное время выхода, оставить комментарий и посмотреть список выходов на дату.

```js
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
```
