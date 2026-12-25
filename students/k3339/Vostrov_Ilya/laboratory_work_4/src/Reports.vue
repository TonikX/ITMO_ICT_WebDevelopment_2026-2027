<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { date, education } from './catalog'
const monthly = useRoute().params.section === 'reports'
const month = ref(new Date().toISOString().slice(0, 7))
const report = ref(),
  stats = ref(),
  groups = ref([]),
  error = ref('')
async function load() {
  error.value = ''
  report.value = null
  try {
    if (monthly) {
      const [year, m] = month.value.split('-')
      report.value = await api.get('reports/monthly/', {
        params: { year, month: m },
      })
    } else {
      const [young, edu, late, rare] = await Promise.all(
        ['under-20', 'education', 'overdue', 'rare-books'].map((k) =>
          api.get('analytics/' + k + '/'),
        ),
      )
      stats.value = { young: young.count, ...edu }
      groups.value = [
        ['Просроченные выдачи', late],
        ['Редкие книги на руках', rare],
      ]
    }
  } catch (e) {
    error.value = e.message
  }
}
onMounted(load)
</script>
<template>
  <h1>{{ monthly ? 'Отчёт за месяц' : 'Аналитика' }}</h1>
  <p class="error" v-if="error">{{ error }}</p>
  <template v-if="monthly">
    <form class="tools" @submit.prevent="load">
      <input
        v-model="month"
        type="month"
        min="1900-01"
        max="9998-12"
        required
        @change="report = null"
      /><v-btn type="submit">Сформировать</v-btn>
    </form>
    <template v-if="report">
      <h3>Новые читатели · {{ report.new_readers.total }}</h3>
      <div class="metrics">
        <article v-for="h in report.new_readers.halls">
          {{ h.hall_name }}<b>{{ h.count }}</b>
        </article>
      </div>
      <h3>На конец дня</h3>
      <p>Экземпляры / читатели</p>
      <div class="panel">
        <table>
          <thead>
            <tr>
              <th>Дата</th>
              <th v-for="h in report.daily[0]?.halls">{{ h.hall_name }}</th>
              <th>Итого</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="day in report.daily">
              <td>{{ date(day.date) }}</td>
              <td v-for="h in [...day.halls, day.total]">
                {{ h.books }} / {{ h.readers }}
              </td>
            </tr>
          </tbody>
        </table>
      </div></template
    ></template
  >
  <template v-else-if="stats">
    <div class="metrics">
      <article>
        Читатели<b>{{ stats.total }}</b>
      </article>
      <article>
        Младше 20 лет<b>{{ stats.young }}</b>
      </article>
      <article v-for="(n, k) in stats.percentages">
        {{ education[k] }}<b>{{ n }}%</b>
      </article>
    </div>
    <template v-for="[title, items] in groups"
      ><h3>{{ title }} · {{ items.length }}</h3>
      <div class="panel">
        <table>
          <thead>
            <tr>
              <th>Читатель</th>
              <th>Книга</th>
              <th>Дата выдачи</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="l in items">
              <td>
                <router-link :to="'/readers?id=' + l.reader">{{
                  l.reader_name
                }}</router-link>
              </td>
              <td>{{ l.book_info.title }}</td>
              <td>{{ date(l.issued_at) }}</td>
            </tr>
          </tbody>
        </table>
        <p v-if="!items.length">Нет выдач</p>
      </div></template
    ></template
  >
</template>
