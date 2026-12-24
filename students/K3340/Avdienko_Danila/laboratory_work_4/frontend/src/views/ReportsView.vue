<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'

const props = defineProps(['token'])
const cities = ref([])
const cityCount = ref(null)
const report = ref(null)
const error = ref('')

const columns = [
  { title: 'Номер', key: 'roomNumber' },
  { title: 'Гостей', key: 'guestCount' },
  { title: 'Доход', key: 'income' }
]

onMounted(async () => {
  try {
    cities.value = await api('/stays/cities', props.token)
  } catch (e) {
    error.value = e.message
  }
})

async function loadCityCount(city) {
  error.value = ''
  cityCount.value = null

  try {
    cityCount.value = await api(`/stays/guest-count?city=${encodeURIComponent(city)}`, props.token)
  } catch (e) {
    error.value = e.message
  }
}

async function loadQuarter(quarter) {
  error.value = ''
  report.value = null

  try {
    report.value = await api(`/reports/quarter?quarter=${quarter}`, props.token) // год определяет сервер
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <h2>Отчёты</h2>
  <p v-if="error">{{ error }}</p>

  <h3>Гости по городу прибытия</h3>
  <v-select :items="cities" label="Город" @update:model-value="loadCityCount" />
  <p v-if="cityCount !== null">Количество гостей: {{ cityCount }}</p>

  <h3>Отчёт за квартал текущего года</h3>
  <v-select :items="[1, 2, 3, 4]" label="Квартал" @update:model-value="loadQuarter" />

  <template v-if="report">
    <p>Гостей за квартал: {{ report.guestCount }}</p>
    <p>Общий доход: {{ report.totalIncome }}</p>
    <v-data-table :headers="columns" :items="report.rooms" />
  </template>
</template>