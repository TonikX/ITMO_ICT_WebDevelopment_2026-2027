<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api, fmt, price, days, options } from './api'
const props = defineProps(['db', 'date'])
const kinds = [
  ['quarterly', 'Квартальный отчёт'],
  ['room-visits', 'Кто жил в номере'],
  ['city', 'Гости из города'],
  ['cleaners', 'Кто убирает номер'],
  ['co-guests', 'Совпадения по датам'],
]
const kind = ref('quarterly'),
  result = ref(null),
  error = ref(''),
  busy = ref(false)
const quarter = ref(Math.ceil(+props.date.slice(5, 7) / 3)),
  start = ref(props.date.slice(0, 4) + '-01-01')
const end = ref(new Date(Date.parse(props.date) + 86400000).toISOString().slice(0, 10))
const guest = ref(),
  room = ref(),
  city = ref('')
const weekday = ref(new Date(props.date).getUTCDay() || 7)
const guests = computed(() =>
  props.db.guests.filter(
    (g) =>
      kind.value !== 'cleaners' || props.db.stays.some((s) => !s.check_out && s.guest === g.id),
  ),
)
const params = computed(() => {
  switch (kind.value) {
    case 'quarterly':
      return { quarter: quarter.value }
    case 'city':
      return { city: city.value.trim() }
    case 'cleaners':
      return { guest: guest.value, weekday: weekday.value }
    case 'room-visits':
      return { room: room.value, start: start.value, end: end.value }
    default:
      return { guest: guest.value, start: start.value, end: end.value }
  }
})
let version = 0
watch(params, () => {
  version++
  result.value = null
  error.value = ''
  busy.value = false
})
watch(kind, () => {
  guest.value = undefined
})
async function run() {
  const stamp = ++version
  error.value = ''
  if (Object.values(params.value).some((v) => !v)) {
    error.value = 'Заполните все поля запроса.'
    return
  }
  busy.value = true
  try {
    const path = kind.value === 'quarterly' ? 'reports/quarterly' : 'search/' + kind.value
    const response = await api('/api/' + path + '/?' + new URLSearchParams(params.value))
    if (stamp === version) result.value = response
  } catch (e) {
    if (stamp === version) error.value = e.message
  } finally {
    if (stamp === version) busy.value = false
  }
}
onMounted(run)
</script>
<template>
  <section class="panel pad">
    <form class="filters" @submit.prevent="run">
      <v-select
        label="Запрос"
        v-model="kind"
        :items="kinds.map(([value, title]) => ({ value, title }))"
      />
      <v-select
        v-if="kind === 'quarterly'"
        v-model="quarter"
        label="Период"
        :items="options(['I', 'II', 'III', 'IV'].map((q) => q + ' квартал ' + date.slice(0, 4)))"
      />
      <v-text-field v-if="kind === 'city'" label="Город" v-model="city" />
      <v-autocomplete
        v-if="['cleaners', 'co-guests'].includes(kind)"
        label="Постоялец"
        v-model="guest"
        :items="guests"
        item-title="full_name"
        item-value="id"
      />
      <v-select
        v-if="kind === 'cleaners'"
        label="День недели"
        v-model="weekday"
        :items="options(days)"
      />
      <v-select
        v-if="kind === 'room-visits'"
        label="Номер"
        v-model="room"
        :items="db.rooms"
        item-title="number"
        item-value="id"
      />
      <template v-if="['room-visits', 'co-guests'].includes(kind)">
        <v-text-field type="date" label="С даты" v-model="start" />
        <v-text-field type="date" label="До (не включая)" v-model="end" />
      </template>
      <v-btn color="primary" :loading="busy" type="submit">Показать</v-btn>
    </form>
    <p class="err" role="alert" v-if="error">{{ error }}</p>
  </section>
  <template v-if="result">
    <template v-if="kind === 'quarterly'">
      <div class="summary panel pad">
        <div>
          <small>Доход гостиницы за квартал</small>
          <h1>{{ price(result.total_revenue) }}</h1>
        </div>
        <div v-for="(n, f) in result.rooms_per_floor" :key="f">
          <small>Этаж {{ f }} · номеров</small>
          <h2>{{ n }}</h2>
        </div>
      </div>
      <section class="panel scroll">
        <table>
          <thead>
            <tr>
              <th>Номер</th>
              <th>Этаж</th>
              <th>Постояльцев</th>
              <th>Доход</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in result.rooms" :key="r.number">
              <td>№ {{ r.number }}</td>
              <td>{{ r.floor }}</td>
              <td>{{ r.guest_count }}</td>
              <td>{{ price(r.revenue) }}</td>
            </tr>
          </tbody>
        </table>
      </section>
    </template>
    <section v-else class="panel pad">
      <h2 v-if="kind === 'city'">
        {{ result.city }} · постояльцев за всё время — {{ result.count }}
      </h2>
      <p v-else-if="!result.length">По этому запросу нет записей.</p>
      <div v-else v-for="r in result" :key="r.id" class="entry">
        <template v-if="kind === 'cleaners'"
          >{{ r.employee_name }} · этаж {{ r.floor }} · {{ r.weekday_label }}</template
        >
        <template v-if="kind === 'co-guests'"
          >{{ r.last_name }} {{ r.first_name }} {{ r.patronymic }} · {{ r.city }}</template
        >
        <template v-if="kind === 'room-visits'"
          >{{ r.guest_name }} · {{ fmt(r.check_in) }} —
          {{ r.check_out ? fmt(r.check_out) : 'по настоящее время' }}</template
        >
      </div>
    </section>
  </template>
</template>
