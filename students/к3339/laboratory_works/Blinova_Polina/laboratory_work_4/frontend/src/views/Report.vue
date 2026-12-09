<script setup>
import { computed, ref } from 'vue'
import { get, messageForError } from '../api.js'
import { reportCell } from '../library.js'
import DataTable from '../components/DataTable.vue'

const now = new Date()
const year = ref(now.getUTCFullYear())
const month = ref(now.getUTCMonth() + 1)
const report = ref(null)
const busy = ref(false)
const error = ref('')
const hallId = ref('')
const months = Array.from({ length: 12 }, (_, index) => ({
  value: index + 1,
  label: new Intl.DateTimeFormat('ru', { month: 'long', timeZone: 'UTC' }).format(new Date(Date.UTC(2026, index, 1))),
}))
const halls = computed(() => report.value?.new_readers?.halls ?? [])
const days = computed(() => report.value?.daily_statistics ?? [])
const rows = computed(() => days.value.map(day => ({
  date: day.date,
  copies: reportCell(day, 'books_count', hallId.value),
  readers: reportCell(day, 'readers_count', hallId.value),
  note: !day.data_available ? 'Данные недоступны' : day.is_partial_day ? 'Неполный день' : 'Учтено',
})))
const columns = [
  { key: 'date', label: 'День' }, { key: 'copies', label: 'Экземпляры' },
  { key: 'readers', label: 'Активные читатели' }, { key: 'note', label: 'Данные' },
]
const registrationColumns = [
  { key: 'hall_number', label: 'Номер' }, { key: 'hall_name', label: 'Зал' }, { key: 'registered_count', label: 'Регистрации' },
]
const series = [{ key: 'copies', label: 'Экземпляры', color: '#245a50' }, { key: 'readers', label: 'Читатели', color: '#b06e3a' }]
const chart = computed(() => {
  const scale = Math.max(1, ...rows.value.flatMap(row => [row.copies ?? 0, row.readers ?? 0]))
  const x = index => 24 + index * 570 / Math.max(1, rows.value.length - 1)
  const y = value => 150 - value * 131 / scale
  return series.map(item => {
    const points = rows.value.flatMap((row, i) => row[item.key] == null ? [] : [{ x: x(i), y: y(row[item.key]), row, i }])
    const lines = points.slice(1).flatMap((point, index) => {
      const prev = points[index]
      return point.i === prev.i + 1 ? [{ x1: prev.x, y1: prev.y, x2: point.x, y2: point.y }] : []
    })
    return { ...item, points, lines }
  })
})

async function load() {
  error.value = ''
  report.value = null
  busy.value = true
  try {
    report.value = await get('analytics/monthly_report/', { year: year.value, month: month.value })
    hallId.value = ''
  } catch (problem) {
    error.value = messageForError(problem, { year: 'Год', month: 'Месяц' })
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <h1>Ежемесячный отчёт</h1>
  <p class="subtitle">Фонд, активные читатели и новые регистрации за выбранный период</p>
  <v-card class="panel">
    <form class="toolbar" @submit.prevent="load">
      <label class="field">Год<input v-model.number="year" type="number" min="1900" max="9998" required></label>
      <label class="field">Месяц<select v-model="month">
        <option v-for="item in months" :key="item.value" :value="item.value">{{ item.label }}</option>
      </select></label>
      <v-btn type="submit" color="primary" :loading="busy">Сформировать отчёт</v-btn>
    </form>
  </v-card>
  <v-alert v-if="error" type="error" variant="tonal" class="error">{{ error }}</v-alert>
  <template v-if="report">
    <v-alert v-if="!report.history_complete" type="info" variant="tonal" class="mb-4">
      История периода неполная. Начало доступного учёта — {{ report.history_available_from?.slice(0, 10) || 'не указано' }}.
      Дни без данных показаны прочерками.
    </v-alert>
    <p v-if="!report.month_finished">Месяц ещё продолжается. Статистика текущего дня предварительная.</p>
    <v-card class="panel">
      <h2>Показатели по дням</h2>
      <p>{{ report.report_from }} — {{ report.report_to }} · UTC</p>
      <label class="field mb-4" style="max-width: 320px">Зал<select v-model="hallId">
        <option value="">Вся библиотека</option>
        <option v-for="hall in halls" :key="hall.hall_id" :value="hall.hall_id">{{ hall.hall_number }} · {{ hall.hall_name }}</option>
      </select></label>
      <DataTable :rows="rows" :columns="columns" />
      <h2>Динамика</h2>
      <svg v-if="chart.some(item => item.points.length)" viewBox="0 0 620 175" role="img" aria-labelledby="chart-title" style="width: 100%; max-width: 800px">
        <title id="chart-title">Число экземпляров и читателей по дням. Точные значения в таблице.</title>
        <line x1="24" x2="594" y1="150" y2="150" stroke="#a1b5ab" />
        <g v-for="item in chart" :key="item.key" :stroke="item.color" :fill="item.color">
          <line v-for="(line, index) in item.lines" :key="index" v-bind="line" stroke-width="2" />
          <circle v-for="p in item.points" :key="p.i" :cx="p.x" :cy="p.y" :r="p.row.note === 'Неполный день' ? 5 : 3">
            <title>{{ p.row.date }} · {{ item.label }} · {{ p.row[item.key] }} · {{ p.row.note }}</title>
          </circle>
        </g>
      </svg>
      <ul class="ml-5"><li v-for="item in series" :key="item.key" :style="{ color: item.color }">{{ item.label }}</li></ul>
    </v-card>
    <v-card class="panel">
      <h2>Регистрации за месяц</h2>
      <p>По библиотеке — {{ days.some(day => day.data_available) ? (report.new_readers?.total ?? '—') : '—' }}.</p>
      <p v-if="!report.new_readers?.history_complete">Указаны только регистрации за доступную часть периода.</p>
      <DataTable :rows="days.some(day => day.data_available) ? halls : []" :columns="registrationColumns" />
    </v-card>
  </template>
</template>
