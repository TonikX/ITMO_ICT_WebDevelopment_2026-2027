<template>
  <section>
    <div class="page-title">
      <h1 class="text-h5">Маршруты</h1>
      <v-btn v-if="!form && !loading" color="primary" @click="form = {}">Добавить маршрут</v-btn>
    </div>
    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <v-progress-linear v-if="loading" indeterminate color="primary" aria-label="Загрузка маршрутов" />
    <EditForm v-else-if="form" title="Карточка маршрута" url="/api/routes/" :id="form.route_id"
              :fields="form" @saved="load" @cancel="form = null">
      <v-col cols="12" md="2">
        <v-text-field v-model.trim="form.route_number" label="Номер маршрута" maxlength="5" required />
      </v-col>
      <v-col cols="12" sm="6" md="5">
        <v-text-field v-model.trim="form.start_stop" label="Начальная остановка" required />
      </v-col>
      <v-col cols="12" sm="6" md="5">
        <v-text-field v-model.trim="form.end_stop" label="Конечная остановка" required />
      </v-col>
      <v-col cols="12" sm="6" md="3">
        <v-text-field v-model="form.opens_at" label="Начало движения" type="time" required />
      </v-col>
      <v-col cols="12" sm="6" md="3">
        <v-text-field v-model="form.closes_at" label="Окончание движения" type="time" required />
      </v-col>
      <v-col cols="12" sm="6" md="3">
        <v-text-field v-model.number="form.interval_minutes" label="Интервал, мин" type="number" min="1" required />
      </v-col>
      <v-col cols="12" sm="6" md="3">
        <v-text-field v-model.number="form.duration_minutes" label="Время в пути, мин" type="number" min="1" required />
      </v-col>
      <v-col v-if="form.route_id" cols="12">Автобусы по графику — {{ plates || 'нет назначений' }}</v-col>
    </EditForm>
    <v-table v-else-if="routes.length">
      <thead><tr><th>№</th><th>Остановки</th><th>Часы движения</th><th>Интервал, мин</th><th>В пути, мин</th><th></th></tr></thead>
      <tbody>
        <tr v-for="route in routes" :key="route.route_id">
          <td><strong>{{ route.route_number }}</strong></td>
          <td>{{ route.start_stop }} — {{ route.end_stop }}</td>
          <td>{{ route.opens_at.slice(0, 5) }}–{{ route.closes_at.slice(0, 5) }}</td>
          <td>{{ route.interval_minutes }}</td><td>{{ route.duration_minutes }}</td>
          <td><v-btn color="primary" variant="text" @click="edit(route.route_id)">Открыть</v-btn></td>
        </tr>
      </tbody>
    </v-table>
    <p v-else-if="!error" class="empty">Маршрутов пока нет.</p>
  </section>
</template>

<script>
import EditForm from '@/components/EditForm.vue'
import { api, errorMessage } from '@/api'

export default {
  components: { EditForm },
  data() {
    return { routes: [], form: null, plates: '', loading: false, error: '' }
  },
  mounted() {
    this.load()
  },
  methods: {
    async load() {
      this.form = null
      this.error = ''
      this.loading = true
      try {
        this.routes = (await api.get('/api/routes/')).data
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.loading = false
      }
    },
    async edit(id) {
      this.error = ''
      this.loading = true
      try {
        const { data } = await api.get('/api/routes/' + id + '/')
        const { scheduled_buses, ...route } = data
        this.plates = scheduled_buses.map(bus => bus.plate).join(', ')
        this.form = route
      } catch (error) {
        this.error = errorMessage(error)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>
