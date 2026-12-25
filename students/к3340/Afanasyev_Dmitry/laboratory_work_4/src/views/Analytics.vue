<script setup>
import { ref, watch } from 'vue'
import { api } from '../api'
import { term } from '../data'
const stats = ref(null)
const error = ref('')
const frame = ref()

watch(term, async t => {
  if (!t) return
  stats.value = null
  error.value = ''
  const filter = '?year=' + t.year + '&quarter=' + t.quarter
  const path = '/terms/' + t.id + '/'
  try {
    const [subjects, classes, rooms, colleagues, report] = await Promise.all([
      api('/subjects/counts/' + filter),
      api('/terms/counts/' + filter),
      api('/rooms/counts/'),
      api(path + 'colleagues/'),
      api(path + 'report/'),
    ])
    if (t === term.value) stats.value = { subjects, classes, rooms, colleagues, report }
  } catch (e) {
    if (t === term.value) error.value = e.message
  }
}, { immediate: true })
</script>
<template>
  <RouterLink v-if="!term" to="/classes">Создать класс</RouterLink>
  <p v-else-if="error" role="alert">{{ error }}</p>
  <div v-else-if="stats">
    <div class="split">
      <section class="panel">
        <h2>Учителя по предметам</h2>
        <table>
          <thead>
            <tr>
              <th>Предмет</th>
              <th>Учителей</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in stats.subjects" :key="s.name">
              <td>{{ s.name }}</td>
              <td>{{ s.count }}</td>
            </tr>
          </tbody>
        </table>
      </section>
      <section class="panel">
        <h2>Состав классов</h2>
        <table>
          <thead>
            <tr>
              <th>Класс</th>
              <th>Мальчики</th>
              <th>Девочки</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in stats.classes" :key="c.id">
              <td>{{ c.code }}</td>
              <td>{{ c.boys }}</td>
              <td>{{ c.girls }}</td>
            </tr>
          </tbody>
        </table>
      </section>
      <section class="panel">
        <h2>Кабинеты</h2>
        <p>Базовые · {{ stats.rooms.basic }}</p>
        <p>Профильные · {{ stats.rooms.profile }}</p>
      </section>
      <section class="panel">
        <h2>Коллеги учителя информатики · {{ term.code }}</h2>
        <p>{{ stats.colleagues.map((t) => t.name).join(', ') || 'Совпадений нет' }}</p>
      </section>
    </div>
    <section class="panel">
      <div class="row">
        <h2>Ведомость успеваемости</h2>
        <v-btn @click="frame.contentWindow.print()">Печать</v-btn>
      </div>
      <iframe
        ref="frame"
        title="Ведомость"
        sandbox="allow-same-origin allow-modals"
        :srcdoc="stats.report"
        @load="frame.style.height = frame.contentDocument.body.scrollHeight + 40 + 'px'"
      ></iframe>
    </section>
  </div>
  <v-progress-linear v-else indeterminate />
</template>
