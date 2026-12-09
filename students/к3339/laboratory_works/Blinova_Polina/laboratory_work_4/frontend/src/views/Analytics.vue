<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { get, list, messageForError } from '../api.js'
import { dateTime, nameOf } from '../library.js'
import DataTable from '../components/DataTable.vue'

const tasks = [
  { id: 'reader', title: 'Книги заданного читателя' },
  { id: 'overdue', title: 'Выдачи старше календарного месяца', path: 'overdue_loans/' },
  { id: 'rare', title: 'Закреплённые редкие книги', path: 'rare_books_readers/' },
  { id: 'young', title: 'Читатели младше 20 лет', path: 'young_readers/' },
  { id: 'education', title: 'Образование и учёная степень', path: 'education_stats/' },
]
const route = useRoute()
const selected = ref(tasks.some(task => task.id === route.query.query) ? route.query.query : 'reader')
const readers = ref([])
const readerId = ref('')
const error = ref('')
const optionsError = ref('')
const result = ref(null)
const busy = ref(false)
const task = computed(() => tasks.find(item => item.id === selected.value))
const loanColumns = [
  { key: 'reader_name', label: 'Читатель' }, { key: 'book_title', label: 'Книга' },
  { key: 'inventory_number', label: 'Экземпляр' },
  { key: 'issued_at', label: 'Дата выдачи (UTC)', display: row => dateTime(row.issued_at) },
]
const youngColumns = [
  { key: 'ticket_number', label: 'Читательский билет' }, { key: 'name', label: 'ФИО', display: nameOf },
  { key: 'birth_date', label: 'Дата рождения' }, { key: 'hall_name', label: 'Читальный зал' },
]
const educationColumns = [
  { key: 'label', label: 'Показатель' }, { key: 'count', label: 'Читателей' },
  { key: 'percentage', label: 'Доля', display: row => new Intl.NumberFormat('ru', { maximumFractionDigits: 2 }).format(row.percentage) + ' %' },
]
const educationRows = computed(() => (result.value?.education || []).map(row => ({ ...row, id: row.education })))
const degree = computed(() => result.value?.academic_degree ? [{ ...result.value.academic_degree, label: 'Имеют учёную степень' }] : [])
let sequence = 0

function reset() {
  sequence += 1
  error.value = ''
  result.value = null
  busy.value = false
}

async function load() {
  const id = ++sequence
  error.value = ''
  result.value = null
  busy.value = true
  const path = selected.value === 'reader' ? 'readers/' + readerId.value + '/books/' : 'analytics/' + task.value.path
  try {
    const data = await get(path)
    if (id === sequence) result.value = data
  } catch (problem) {
    if (id === sequence) error.value = messageForError(problem)
  } finally {
    if (id === sequence) busy.value = false
  }
}

onMounted(async () => {
  if (selected.value !== 'reader') void load()
  try { readers.value = await list('readers/') } catch (problem) { optionsError.value = messageForError(problem) }
})
</script>

<template>
  <h1>Аналитика</h1>
  <p class="subtitle">Пять запросов по читателям и фонду</p>
  <v-card class="panel">
    <form class="toolbar" @submit.prevent="load">
      <label class="field">Запрос<select id="analytics-query" v-model="selected" @change="reset">
        <option v-for="item in tasks" :key="item.id" :value="item.id">{{ item.title }}</option>
      </select></label>
      <label v-if="selected === 'reader'" class="field">Читатель<select id="analytics-reader" v-model="readerId" required @change="reset">
        <option value="">Выберите читателя</option>
        <option v-for="reader in readers" :key="reader.id" :value="reader.id">{{ reader.ticket_number }} · {{ nameOf(reader) }}</option>
      </select></label>
      <v-btn type="submit" color="primary" :loading="busy" :disabled="selected === 'reader' && !readerId">Выполнить</v-btn>
    </form>
    <v-alert v-if="selected === 'reader' && optionsError" type="error" variant="tonal" class="error">{{ optionsError }}</v-alert>
  </v-card>
  <v-alert v-if="error" type="error" variant="tonal" class="error">{{ error }}</v-alert>
  <v-card v-if="result" class="panel">
    <h2>{{ task.title }}</h2>
    <template v-if="selected === 'education'">
      <p>Активных читателей — {{ result.total_readers }}.</p>
      <DataTable :rows="educationRows" :columns="educationColumns" />
      <div v-for="row in educationRows" :key="row.id" class="mb-3">
        <p>{{ row.label }} · {{ row.percentage }} %</p>
        <v-progress-linear color="primary" height="9" :model-value="row.percentage" :aria-label="row.label" />
      </div>
      <h2>Учёная степень</h2>
      <DataTable :rows="degree" :columns="educationColumns" />
      <v-progress-linear v-if="degree.length" color="primary" height="9" :model-value="degree[0].percentage" aria-label="Доля читателей с учёной степенью" />
    </template>
    <template v-else-if="selected === 'young'">
      <p>Количество — {{ result.count }}.</p>
      <DataTable :rows="result.readers || []" :columns="youngColumns" />
    </template>
    <DataTable v-else :rows="Array.isArray(result) ? result : result.results || []" :columns="loanColumns" />
  </v-card>
</template>
