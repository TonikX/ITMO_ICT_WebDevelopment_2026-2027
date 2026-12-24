<template>
  <div>
    <div class="d-flex align-center mb-4">
      <h1>Рейсы</h1>
      <v-spacer />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreate">Добавить рейс</v-btn>
    </div>

    <v-table>
      <thead>
        <tr>
          <th>Номер</th>
          <th>Маршрут</th>
          <th>Борт</th>
          <th>Экипаж</th>
          <th>Вылет</th>
          <th>Прилёт</th>
          <th>Билетов</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="f in flights" :key="f.id">
          <td>{{ f.flight_number }}</td>
          <td>{{ routeLabel(f.route) }}</td>
          <td>{{ aircraftLabel(f.aircraft) }}</td>
          <td>{{ crewLabel(f.crew) }}</td>
          <td>{{ f.departure_dt?.replace('T', ' ').slice(0, 16) }}</td>
          <td>{{ f.arrival_dt?.replace('T', ' ').slice(0, 16) }}</td>
          <td>{{ f.tickets_sold }}</td>
          <td class="text-right">
            <v-btn icon="mdi-pencil" size="small" variant="text" @click="openEdit(f)" />
            <v-btn icon="mdi-delete" size="small" variant="text" color="red" @click="remove(f)" />
          </td>
        </tr>
      </tbody>
    </v-table>

    <v-dialog v-model="dialog" max-width="700">
      <v-card>
        <v-card-title>{{ editing ? 'Редактировать рейс' : 'Новый рейс' }}</v-card-title>
        <v-card-text>
          <v-text-field label="Номер рейса" v-model="form.flight_number" />

          <v-select
            label="Маршрут"
            v-model="form.route"
            :items="routes"
            :item-title="routeLabel"
            item-value="id"
          />
          <v-select
            label="Самолёт"
            v-model="form.aircraft"
            :items="aircrafts"
            :item-title="aircraftLabel"
            item-value="id"
          />
          <v-select
            label="Экипаж"
            v-model="form.crew"
            :items="crews"
            item-title="name"
            item-value="id"
          />

          <v-text-field
            label="Вылет"
            type="datetime-local"
            v-model="form.departure_dt"
          />
          <v-text-field
            label="Прилёт"
            type="datetime-local"
            v-model="form.arrival_dt"
          />
          <v-text-field label="Продано билетов" type="number" v-model.number="form.tickets_sold" />
        </v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Отмена</v-btn>
          <v-btn color="primary" @click="save">Сохранить</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import http from '@/api/http'

const flights = ref([])
const routes = ref([])
const aircrafts = ref([])
const crews = ref([])
const airports = ref([])

const dialog = ref(false)
const editing = ref(null)
const form = ref({})

function emptyForm() {
  return {
    flight_number: '',
    route: null,
    aircraft: null,
    crew: null,
    departure_dt: '',
    arrival_dt: '',
    tickets_sold: 0,
  }
}

function airportName(id) {
  const a = airports.value.find((x) => x.id === id)
  return a ? `${a.name} (${a.city})` : id
}

function routeLabel(routeOrId) {
  const r = typeof routeOrId === 'object' && routeOrId !== null
    ? routeOrId
    : routes.value.find((x) => x.id === routeOrId)
  if (!r) return routeOrId
  return `${airportName(r.departure_airport)} → ${airportName(r.destination_airport)} (${r.distance} км)`
}

function aircraftLabel(a) {
  return typeof a === 'object' && a !== null ? a.register_number : (aircrafts.value.find(x => x.id === a)?.register_number || a)
}

function crewLabel(c) {
  return typeof c === 'object' && c !== null ? c.name : (crews.value.find(x => x.id === c)?.name || c)
}

async function load() {
  const [f, r, a, c, ap] = await Promise.all([
    http.get('/api/airport/flights/'),
    http.get('/api/airport/routes/'),
    http.get('/api/airport/aircrafts/'),
    http.get('/api/airport/crews/'),
    http.get('/api/airport/airports/'),
  ])
  flights.value = f.data
  routes.value = r.data
  aircrafts.value = a.data
  crews.value = c.data
  airports.value = ap.data
}

function openCreate() {
  editing.value = null
  form.value = emptyForm()
  dialog.value = true
}

function openEdit(f) {
  editing.value = f
  form.value = {
    ...f,
    departure_dt: f.departure_dt ? f.departure_dt.slice(0, 16) : '',
    arrival_dt: f.arrival_dt ? f.arrival_dt.slice(0, 16) : '',
  }
  dialog.value = true
}

function toIso(v) {
  if (!v) return v
  let s = v
  if (s.length === 16) s += ':00'
  if (!/[zZ]|[+-]\d\d:\d\d$/.test(s)) s += '+00:00'
  return s
}

async function save() {
  try {
    const payload = { ...form.value }
    payload.departure_dt = toIso(payload.departure_dt)
    payload.arrival_dt = toIso(payload.arrival_dt)

    console.log('PAYLOAD:', JSON.stringify(payload))

    if (editing.value) {
      await http.put(`/api/airport/flights/${editing.value.id}/`, payload)
    } else {
      await http.post('/api/airport/flights/', payload)
    }
    dialog.value = false
    await load()
  } catch (e) {
    alert('Ошибка: ' + JSON.stringify(e.response?.data || e.message))
  }
}

async function remove(f) {
  if (!confirm(`Удалить рейс ${f.flight_number}?`)) return
  try {
    await http.delete(`/api/airport/flights/${f.id}/`)
    await load()
  } catch (e) {
    alert('Ошибка: ' + JSON.stringify(e.response?.data || e.message))
  }
}

onMounted(load)
</script>