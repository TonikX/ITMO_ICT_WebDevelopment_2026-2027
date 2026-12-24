<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'

const props = defineProps(['token', 'weekdays'])
const guests = ref([])
const guestId = ref(null)
const weekday = ref(null)
const results = ref(null)
const error = ref('')

const columns = [
  { title: 'Дата уборки', key: 'cleaningDate' },
  { title: 'Номер', key: 'roomNumber' },
  { title: 'Фамилия', key: 'lastName' },
  { title: 'Имя', key: 'firstName' },
  { title: 'Отчество', key: 'middleName' }
]

onMounted(async () => {
  try {
    guests.value = await api('/stays/guests', props.token) // используем тот же список гостей, что в проживаниях
  } catch (e) {
    error.value = e.message
  }
})

async function search() {
  error.value = ''
  results.value = null

  try {
    results.value = await api(
        `/stays/guest-cleaners?guestId=${guestId.value}&weekday=${weekday.value}`,
        props.token
    )
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <h3>Кто убирал номер гостя</h3>

  <v-form @submit.prevent="search">
    <v-select v-model="guestId" :items="guests" item-title="fullName" item-value="id" label="Гость" />
    <v-select v-model="weekday" :items="props.weekdays" label="День недели" />
    <v-btn type="submit" :disabled="!guestId || !weekday">Найти</v-btn>
  </v-form>

  <p v-if="error">{{ error }}</p>
  <v-data-table v-if="results" :headers="columns" :items="results" no-data-text="Уборок не найдено" />
</template>