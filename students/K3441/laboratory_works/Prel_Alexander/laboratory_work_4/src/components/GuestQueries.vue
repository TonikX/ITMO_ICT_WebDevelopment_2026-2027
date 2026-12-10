<script setup>
import { ref } from 'vue'
import { hotelDay, moment, nameOf, report, useRequest } from '../hotel.js'
import RequestNotice from './RequestNotice.vue'
defineProps({ rooms: Array, clients: Array })
const kind = ref('room-clients'),
  room = ref(''),
  client = ref(''),
  city = ref('')
const end = ref(hotelDay()),
  start = ref(end.value.slice(0, 8) + '01'),
  result = ref(null)
const { state, run } = useRequest()
function search() {
  run(async () => {
    result.value = null
    const params =
      kind.value === 'city-count' ? { city: city.value } : { start: start.value, end: end.value }
    if (kind.value === 'room-clients') params.room = room.value
    if (kind.value === 'co-residents') params.client = client.value
    result.value = await report(kind.value, params)
  })
}
</script>
<template>
  <section>
    <h2>Поиск по проживаниям</h2>
    <form class="fields" @submit.prevent="search" @input="result = null">
      <label>
        Запрос
        <select aria-label="Запрос" v-model="kind" :disabled="state.busy">
          <option value="room-clients">Гости номера за период</option>
          <option value="city-count">Число гостей из города</option>
          <option value="co-residents">Кто жил в те же дни</option>
        </select>
      </label>
      <label v-if="kind === 'room-clients'">
        Номер для поиска
        <select aria-label="Номер для поиска" v-model="room" required>
          <option disabled value="">Выберите номер</option>
          <option v-for="r in rooms" :key="r.id" :value="r.id">{{ r.number }}</option>
        </select>
      </label>
      <label v-if="kind === 'co-residents'">
        Гость для поиска
        <select aria-label="Гость для поиска" v-model="client" required>
          <option disabled value="">Выберите гостя</option>
          <option v-for="c in clients" :key="c.id" :value="c.id">{{ nameOf(c) }}</option>
        </select>
      </label>
      <label v-if="kind === 'city-count'">
        Город прибытия
        <input v-model.trim="city" required />
      </label>
      <template v-else>
        <label>
          С даты
          <input v-model="start" type="date" required />
        </label>
        <label>
          По дату
          <input v-model="end" type="date" :min="start" required />
        </label>
      </template>
      <button class="primary" :disabled="state.busy">Найти</button>
    </form>
    <RequestNotice :state="state" />
    <template v-if="result">
      <p v-if="kind === 'city-count'">
        Гостей из города «{{ result.city }}» — {{ result.clients_count }}.
      </p>
      <template v-else-if="kind === 'room-clients'">
        <p>Гостей в номере {{ result.room }} — {{ result.clients_count }}.</p>
        <ul>
          <li v-for="s in result.stays" :key="s.id">
            {{ s.client_name }} · {{ moment(s.check_in) }} —
            {{ s.check_out ? moment(s.check_out) : 'по настоящее время' }}
          </li>
        </ul>
      </template>
      <template v-else>
        <p>Совпадений — {{ result.count }}.</p>
        <ul>
          <li v-for="c in result.results" :key="c.id">
            {{ c.name }} · {{ c.city }}, {{ c.home_address }}
          </li>
        </ul>
      </template>
    </template>
  </section>
</template>
