<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { mdiPlus, mdiRefresh } from '@mdi/js'
import { user, read, errorText } from '../api.js'
import { statuses } from '../format.js'
import AscentList from '../components/AscentList.vue'
import Plan from '../components/Plan.vue'

const router = useRouter()
const options = Object.entries(statuses).map(([value, title]) => ({ value, title }))
const filters = ref({})
const rows = ref([])
const mountains = ref([])
const loading = ref(false)
const error = ref('')
const planning = ref(false)
let request = 0

async function load() {
  const number = ++request
  error.value = ''
  loading.value = true
  try {
    const { date, status, mountain } = filters.value
    const data = await read('ascents/', { date: date || undefined, status, mountain })
    if (number === request) rows.value = data
  } catch (e) {
    if (number === request) error.value = errorText(e)
  } finally {
    if (number === request) loading.value = false
  }
}
async function refresh() {
  await load()
  try {
    mountains.value = await read('mountains/')
  } catch (e) {
    error.value = errorText(e)
  }
}
watch(filters, load, { deep: true })
onMounted(refresh)
</script>

<template>
  <div class="stack">
    <div class="journal-title">
      <h1>Восхождения</h1>
      <v-btn v-if="user?.is_staff" :prepend-icon="mdiPlus" color="primary" @click="planning = true">Новое восхождение</v-btn>
    </div>
    <div class="filters" role="search" aria-label="Фильтры журнала">
      <v-select v-model="filters.mountain" clearable :items="mountains" item-title="name" item-value="id" label="Вершина"/>
      <v-select v-model="filters.status" clearable :items="options" label="Статус"/>
      <v-text-field v-model="filters.date" type="date" clearable label="Дата по плану" name="date"/>
      <v-btn variant="text" color="primary" @click="filters = {}">Сбросить</v-btn>
      <v-btn variant="text" :icon="mdiRefresh" aria-label="Обновить" @click="refresh"/>
    </div>
    <span class="sr-only" aria-live="polite">{{ loading ? 'Загружаю журнал' : 'Найдено записей: ' + rows.length }}</span>
    <v-alert v-if="error" type="error">{{ error }}</v-alert>
    <v-progress-linear v-else-if="loading" indeterminate color="primary"/>
    <AscentList v-else :rows="rows"/>
    <Plan v-if="planning" @close="planning = false" @saved="id => router.push('/ascents/' + id)"/>
  </div>
</template>
