<script setup>
import { ref, onMounted } from 'vue'
import { hotelDay, money, report, useRequest } from '../hotel.js'
import RequestNotice from '../components/RequestNotice.vue'
const quarter = ref(Math.ceil(Number(hotelDay().slice(5, 7)) / 3)),
  result = ref(null)
const { state, run } = useRequest()
function load() {
  run(async () => {
    result.value = null
    result.value = await report('quarterly', { quarter: quarter.value })
  })
}
onMounted(load)
</script>
<template>
  <h1>Квартальный отчёт</h1>
  <label>
    Квартал {{ hotelDay().slice(0, 4) }} года
    <select
      :aria-label="'Квартал ' + hotelDay().slice(0, 4) + ' года'"
      v-model="quarter"
      :disabled="state.busy"
      @change="load"
    >
      <option v-for="n in 4" :key="n" :value="n">{{ n }} квартал</option>
    </select>
  </label>
  <RequestNotice :state="state" />
  <template v-if="result">
    <p class="metric">
      Доход гостиницы за {{ result.quarter }} квартал
      <strong>{{ money(result.total_revenue) }}</strong>
    </p>
    <p>Начисления за период {{ result.start }} — {{ result.end }} по данным на {{ result.as_of }}.</p>
    <section>
      <h2>По номерам</h2>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th>Номер</th>
              <th>Этаж</th>
              <th>Разных гостей</th>
              <th>Начислено</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in result.rooms" :key="r.room">
              <th>{{ r.number }}</th>
              <td>{{ r.floor }}</td>
              <td>{{ r.clients_count }}</td>
              <td>{{ money(r.revenue) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p v-if="!result.rooms.length">Номеров пока нет.</p>
    </section>
    <section>
      <h2>По этажам</h2>
      <ul>
        <li v-for="f in result.floors" :key="f.id">Этаж {{ f.number }} · номеров {{ f.rooms_count }}</li>
      </ul>
    </section>
  </template>
</template>
