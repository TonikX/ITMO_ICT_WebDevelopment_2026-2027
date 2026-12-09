<script setup>
import { onMounted, ref } from 'vue'
import { list, messageForError } from '../api.js'

const cards = ref([])
const error = ref('')
const busy = ref(false)
const stats = [
  ['Читальные залы', 'halls/', '/halls'],
  ['Активные читатели', 'readers/', '/readers', rows => rows.filter(row => row.is_active).length],
  ['Книги в каталоге', 'books/', '/books'],
  ['Экземпляры в фонде', 'copies/', '/copies', rows => rows.filter(row => row.status !== 'written_off').length],
  ['Активные выдачи', 'loans/active/', '/loans?status=active'],
  ['Просроченные выдачи', 'analytics/overdue_loans/', '/analytics?query=overdue'],
]
async function load() {
  busy.value = true
  error.value = ''
  try {
    cards.value = await Promise.all(stats.map(async ([title, api, to, count]) => {
      const rows = await list(api)
      return { title, to, value: count ? count(rows) : rows.length }
    }))
  } catch (problem) {
    error.value = messageForError(problem)
  } finally {
    busy.value = false
  }
}
onMounted(load)
</script>

<template>
  <h1>Обзор библиотеки</h1>
  <p class="subtitle">Фонд, активные читатели и текущие выдачи</p>
  <v-progress-linear v-if="busy" indeterminate color="primary" />
  <v-alert v-if="error" type="error" variant="tonal" class="error">{{ error }}</v-alert>
  <v-btn v-if="error" variant="tonal" @click="load">Обновить</v-btn>
  <div v-else class="cols">
    <v-card v-for="card in cards" :key="card.title" class="panel metric" :to="card.to">
      {{ card.title }}<strong>{{ card.value }}</strong>
    </v-card>
  </div>
</template>
