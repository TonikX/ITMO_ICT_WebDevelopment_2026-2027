<script setup>
import { ref } from 'vue'
import { api } from '../api'

const props = defineProps(['token', 'guests'])
const guestId = ref(null)
const from = ref('')
const to = ref('')
const results = ref(null)
const error = ref('')

const columns = [
  { title: 'Фамилия', key: 'lastName' },
  { title: 'Имя', key: 'firstName' },
  { title: 'Отчество', key: 'middleName' },
  { title: 'Город проживания', key: 'residenceCity' }
]

async function search() {
  error.value = ''
  results.value = null // убираем результаты прошлого поиска

  try {
    results.value = await api(
        `/stays/overlapping-guests?guestId=${guestId.value}&from=${from.value}&to=${to.value}`,
        props.token
    )
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <h3>Кто проживал в те же дни</h3>

  <v-form @submit.prevent="search">
    <v-select v-model="guestId" :items="props.guests" item-title="fullName" item-value="id" label="Гость" />
    <v-text-field v-model="from" label="С даты" type="date" />
    <v-text-field v-model="to" label="По дату" type="date" />
    <v-btn type="submit" :disabled="!guestId || !from || !to">Найти</v-btn>
  </v-form>

  <p v-if="error">{{ error }}</p>
  <v-data-table v-if="results" :headers="columns" :items="results" no-data-text="Совпадений нет" />
</template>