<script setup>
import {ref,onMounted} from 'vue'
import {api} from './api'
const today = new Date()
const period = ref(today.getFullYear()+'-'+String(today.getMonth()+1).padStart(2,'0'))
const stats = ref()
const report = ref()
const error = ref('')
const busy = ref(false)
const education = {primary_education_percent:'Начальное', secondary_education_percent:'Среднее', higher_education_percent:'Высшее', academic_degree_percent:'Учёная степень'}
async function load() {
  error.value = ''
  busy.value = true
  const [year, month] = period.value.split('-')
  report.value = null
  try {
    stats.value = await api('library/analytics/')
    report.value = await api('library/reports/monthly/?year='+year+'&month='+month)
  } catch(e) { error.value = e.message }
  finally { busy.value = false }
}
onMounted(load)
</script>
<template>
  <h1>Отчёты</h1>
  <p class="text-danger">{{error}}</p>
  <section class="panel mb-4" v-if="stats">
    <h2>Читатели на сегодня</h2>
    <p>Младше 20 лет — {{stats.readers_under_20_count}}</p>
    <div class="row mb-3">
      <div class="col-6 col-md-3" v-for="(label,key) in education" :key="key">
        {{label}} <strong>{{stats.education_and_degree_percentages[key]}}%</strong>
      </div>
    </div>
    <details v-for="(label,key) in {readers_holding_book_over_month:'Держат книгу более месяца',readers_holding_rare_books_lte_2:'Взяли редкие книги'}" :key="key">
      <summary>{{label}} ({{stats[key].length}})</summary>
      <p v-for="r in stats[key]" :key="r.id">{{r.ticket_number}} · {{r.full_name}}</p>
    </details>
  </section>
  <section class="panel">
    <form class="d-flex flex-wrap gap-3 align-items-center mb-3" @submit.prevent="load">
      <h2 class="me-auto">Работа за месяц</h2>
      <input type="month" class="form-control w-auto" aria-label="Месяц" v-model="period" required>
      <button class="btn btn-primary" :disabled="busy">Сформировать</button>
    </form>
    <template v-if="report">
      <p>{{report.report_period}} · Новых читателей — {{report.new_readers_summary.total_library}}</p>
      <p v-for="r in report.new_readers_summary.by_rooms" :key="r.room_number">{{r.room_name}} — {{r.new_readers_count}}</p>
      <div class="table-responsive"><table class="table">
        <thead><tr><th>Дата</th><th>Книги</th><th>Читатели</th><th>По залам</th></tr></thead>
        <tbody><tr v-for="day in report.daily_breakdown" :key="day.date">
          <td>{{day.date}}</td><td>{{day.total_books}}</td><td>{{day.total_readers}}</td>
          <td><div v-for="r in day.by_rooms" :key="r.room_number">{{r.room_name}} — книг {{r.books_count}}, читателей {{r.readers_count}}</div></td>
        </tr></tbody>
      </table></div>
    </template>
  </section>
</template>
