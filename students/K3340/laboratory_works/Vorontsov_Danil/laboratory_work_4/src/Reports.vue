<script setup>
import { ref } from 'vue'
import { api, run, busy } from './api'
const props = defineProps({ period:Boolean })
const start = ref('2026-06-01')
const end = ref('2026-07-31')
const result = ref(null)
function load() {
  result.value = null
  run(async () => {
    const suffix = props.period ? '?' + new URLSearchParams({ date_from:start.value, date_to:end.value }) : ''
    const paths = props.period
      ? ['reports/ascents','analytics/climbers-by-period','analytics/ascents-by-period']
      : ['analytics/climbers-per-mountain','analytics/ascents-per-climber','analytics/unattempted-mountains']
    const [main, people, other] = await Promise.all(paths.map(path => api('api/' + path + '/' + suffix)))
    result.value = { main, people, other }
  })
}
load()
</script>

<template>
  <h1>{{ period ? 'Отчёт за период' : 'Статистика' }}</h1>
  <form v-if="period" class="row" @submit.prevent="load" @input="result=null">
    <label>С<input type="date" v-model="start" required></label>
    <label>По<input type="date" v-model="end" :min="start" required></label>
    <v-btn :disabled="busy" type="submit">Сформировать</v-btn>
  </form>
  <template v-if="result && period">
    <div class="summary">
      <v-card>Группы<strong>{{ result.other.length }}</strong></v-card>
      <v-card>Альпинисты<strong>{{ result.people.length }}</strong></v-card>
      <v-card>Всего участий<strong>{{ result.main.total_participations }}</strong></v-card>
    </div>
    <p>{{ result.people.map(c => c.full_name).join(', ') || 'За этот период восхождений нет.' }}</p>
    <section v-for="m in result.main.mountains" :key="m.mountain.id">
      <h2>{{ m.mountain.name }} · {{ m.mountain.height_m }} м</h2>
      <v-table>
        <thead><tr><th>Старт (МСК)</th><th>Организатор</th><th>Маршрут</th><th>Человек</th></tr></thead>
        <tbody><tr v-for="a in m.ascents" :key="a.id">
          <td>{{ a.actual_start_at.slice(0,16).replace('T',' ') }}</td><td>{{ a.organizer_club }}</td>
          <td>{{ a.route_description }}</td><td>{{ a.participant_count }}</td>
        </tr></tbody>
      </v-table>
    </section>
  </template>
  <template v-else-if="result">
    <div class="grid">
      <section>
        <h2>Сколько человек достигло вершины</h2>
        <v-table><tbody><tr v-for="m in result.main" :key="m.id">
          <td>{{ m.name }}</td><td>{{ m.climber_count }}</td>
        </tr></tbody></v-table>
      </section>
      <section>
        <h2>Попытки по альпинистам</h2>
        <v-table><tbody><tr v-for="r in result.people" :key="r.climber_id+'-'+r.mountain_id">
          <td>{{ r.full_name }}</td><td>{{ r.mountain }}</td><td>{{ r.ascent_count }}</td>
        </tr></tbody></v-table>
        <p v-if="!result.people.length">Попыток пока нет.</p>
      </section>
    </div>
    <h2>Вершины без начатых восхождений</h2>
    <p>{{ result.other.map(m => m.name).join(', ') || 'Таких вершин нет.' }}</p>
  </template>
</template>
