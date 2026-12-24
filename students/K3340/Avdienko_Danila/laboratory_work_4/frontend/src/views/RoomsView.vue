<script setup>
import { onMounted, ref } from 'vue'

const props = defineProps(['token'])
const url = 'http://localhost:5038/api/rooms'
const headers = { Authorization: `Bearer ${props.token}` }
const columns = [ // связываем названия колонок с полями ответа
  { title: 'Номер', key: 'number' },
  { title: 'Этаж', key: 'floorNumber' },
  { title: 'Тип', key: 'roomTypeName' },
  { title: 'Телефон', key: 'phoneNumber' },
  { title: 'Цена за сутки', key: 'dailyFee' }
]

const rooms = ref([])
const count = ref(null)
const roomId = ref(null)
const from = ref('')
const to = ref('')
const stays = ref(null)
const error = ref('')

async function get(path) {
  try {
    const response = await fetch(url + path, { headers })
    if (response.ok) return await response.json()
    error.value = 'Не удалось получить данные'
  } catch {
    error.value = 'Не удалось подключиться к серверу'
  }

  return null
}

onMounted(async () => { // загружаем таблицу и счётчик при открытии экрана
  rooms.value = (await get('')) || []
  count.value = await get('/available-count')
})

async function loadStays() {
  error.value = ''
  const data = await get(`/${roomId.value}/stays?from=${from.value}&to=${to.value}`)
  stays.value = data ? data.stays : null
}
</script>

<template>
  <h2>Номера</h2>
  <p v-if="count !== null">Свободных номеров: {{ count }}</p>
  <v-data-table :headers="columns" :items="rooms" />

  <h3>История проживаний</h3>
  <v-form @submit.prevent="loadStays">
    <v-select v-model="roomId" :items="rooms" item-title="number" item-value="id" label="Номер" />
    <v-text-field v-model="from" label="С даты" type="date" />
    <v-text-field v-model="to" label="По дату" type="date" />
    <v-btn type="submit" :disabled="!roomId || !from || !to">Показать</v-btn>
  </v-form>

  <p v-if="error">{{ error }}</p>
  <p v-if="stays && stays.length === 0">За этот период проживаний нет</p>
  <ul v-if="stays">
    <li v-for="stay in stays" :key="stay.id">
      {{ stay.guest.lastName }} {{ stay.guest.firstName }} {{ stay.guest.middleName }}
      — {{ stay.checkIn }} / {{ stay.checkOut || 'ещё проживает' }}
    </li>
  </ul>
</template>