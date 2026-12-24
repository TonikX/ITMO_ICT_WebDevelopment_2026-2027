<script setup>
import { ref, computed, onMounted } from 'vue'
import { mdiPrinterOutline } from '@mdi/js'
import { user, read, errorText } from '../api.js'
import { dateTime } from '../format.js'
import AscentList from '../components/AscentList.vue'

const mountains = ref([])
const unused = ref([])
const history = ref([])
const period = ref({ start: '2026-07-01', end: '2026-07-31' })
const report = ref(null)
const people = ref([])
const ascents = ref([])
const error = ref('')
const periodError = ref('')
const busy = ref(false)
const tab = ref('report')
const max = computed(() => Math.max(1, ...mountains.value.map(m => m.count)))
const tabs = [
  ['report', 'Отчет'], ['people', 'Участники'], ['ascents', 'Выходы']
]
const printReport = () => window.print()

async function load() {
  periodError.value = ''
  report.value = null
  if (period.value.start > period.value.end) {
    periodError.value = 'Начало периода не может быть позже его окончания.'
    return
  }
  busy.value = true
  try {
    const data = await Promise.all(['report/', 'stats/climbers/', 'stats/ascents/'].map(path => read(path, { ...period.value })))
    report.value = data[0]
    people.value = data[1]
    ascents.value = data[2]
  } catch (e) {
    periodError.value = errorText(e)
  } finally {
    busy.value = false
  }
}

onMounted(async () => {
  try {
    mountains.value = await read('stats/mountains/')
    unused.value = await read('stats/unused/')
    if (user.value?.is_staff) {
      await load()
      history.value = await read('stats/history/')
    }
  } catch (e) {
    error.value = errorText(e)
  }
})
</script>

<template>
  <div class="stack">
    <h1 class="screen">Статистика</h1>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <div class="pair screen">
      <section class="panel">
        <h2>Альпинисты по вершинам</h2>
        <p class="muted">Каждого человека учитываем один раз на каждой горе.</p>
        <p v-if="!mountains.length" class="empty">Вершин пока нет</p>
        <div v-for="m in mountains" :key="m.id" class="chart">
          <span>{{ m.name }}</span><div><i :style="{ width: m.count / max * 100 + '%' }"/></div><strong>{{ m.count }}</strong>
        </div>
      </section>
      <section class="panel">
        <h2>Вершины без выходов</h2>
        <p class="muted">Планы и отмененные выходы в расчет не входят.</p>
        <p v-if="!unused.length" class="empty">Таких вершин нет</p>
        <p v-for="m in unused" :key="m.id" class="line">
          <span>{{ m.name }}<small>{{ m.country }}, {{ m.region }}</small></span><strong>{{ m.height_m }} м</strong>
        </p>
      </section>
    </div>
    <template v-if="user?.is_staff">
      <section class="panel stack">
        <h2>Отчет за период</h2>
        <form class="filters screen" @submit.prevent="load">
          <v-text-field v-model="period.start" type="date" label="Начало периода" required :disabled="busy"/>
          <v-text-field v-model="period.end" type="date" label="Конец периода" required :disabled="busy"/>
          <v-btn type="submit" color="primary" :loading="busy">Показать</v-btn>
        </form>
        <v-alert v-if="periodError" type="error">{{ periodError }}</v-alert>
        <template v-if="report">
          <p>С {{ report.start.split('-').reverse().join('.') }} по {{ report.end.split('-').reverse().join('.') }} включительно</p>
          <div class="toolbar screen">
            <div class="tools">
              <v-btn v-for="[key, label] in tabs" :key="key" color="primary"
                :variant="tab === key ? 'tonal' : 'text'" @click="tab = key">{{ label }}</v-btn>
            </div>
            <v-btn v-if="tab === 'report'" variant="text" :prepend-icon="mdiPrinterOutline" @click="printReport">Печать</v-btn>
          </div>
          <div v-if="tab === 'report'" class="scroll">
            <table>
              <thead><tr><th>Вершина</th><th>Старт, МСК</th><th>Отделение</th><th>Участников</th></tr></thead>
              <tbody><tr v-for="r in report.rows" :key="r.id">
                <td><RouterLink :to="'/ascents/' + r.id">{{ r.mountain_name }}</RouterLink></td>
                <td>{{ dateTime(r.actual_start) }}</td><td>{{ r.section_name }}</td><td>{{ r.count }}</td>
              </tr></tbody>
              <tfoot><tr><td colspan="3">Всего участий</td><td>{{ report.total }}</td></tr></tfoot>
            </table>
          </div>
          <AscentList v-else-if="tab === 'ascents'" :rows="ascents"/>
          <div v-else>
            <h3>Участники без повторов ({{ people.length }})</h3>
            <p v-for="p in people" :key="p.id" class="line">{{ p.full_name }}<span>{{ p.club_name }}</span></p>
          </div>
        </template>
      </section>
      <section class="panel screen">
        <h2>История альпинистов за все время</h2>
        <div class="scroll"><table>
          <thead><tr><th>Альпинист</th><th>Вершина</th><th>Выходов</th></tr></thead>
          <tbody><tr v-for="r in history" :key="r.climber + '/' + r.mountain">
            <td>{{ r.full_name }}</td><td>{{ r.mountain_name }}</td><td>{{ r.count }}</td>
          </tr></tbody>
        </table></div>
        <p v-if="!history.length" class="empty">Выходов пока нет</p>
      </section>
    </template>
  </div>
</template>
