<script setup>
import { onMounted, reactive, ref } from 'vue'
import { api } from '../api'
import GuestOverlap from './GuestOverlap.vue'

const guests = ref([])

const props = defineProps(['token'])
const stays = ref([])
const rooms = ref([])
const stayId = ref(null)
const checkoutDate = ref('')
const error = ref('')

const guest = reactive({ // поля запроса на заселение
  passportNumber: '', 
  lastName: '',
  firstName: '',
  middleName: '',
  residenceCity: '',
  departureCity: '',
  roomId: null,
  checkIn: ''
})

const columns = [
  { title: 'Гость', key: 'fullName' },
  { title: 'Номер', key: 'roomNumber' },
  { title: 'Дата заезда', key: 'checkIn' }
]

onMounted(async () => {
  try {
    stays.value = await api('/stays', props.token)
    rooms.value = await api('/rooms', props.token)
    guests.value = await api('/stays/guests', props.token) // загружаем всех гостей для выбора
  } catch (e) {
    error.value = e.message
  }
})

async function save(path, data) {
  error.value = ''

  try {
    await api(path, props.token, 'POST', data)
    stays.value = await api('/stays', props.token)

    if (path === '/stays') {
      guests.value = await api('/stays/guests', props.token) // обновляем список гостей после заселения
    }

    stayId.value = null
  } catch (e) {
    error.value = e.message
  }
}

function checkout() {
  save(`/stays/${stayId.value}/checkout`, { date: checkoutDate.value })
}
</script>

<template>
  <h2>Проживания</h2>
  <p v-if="error">{{ error }}</p>
  <v-data-table :headers="columns" :items="stays" />

  <h3>Заселение</h3>
  <v-form @submit.prevent="save('/stays', guest)">
    <v-text-field v-model="guest.passportNumber" label="Паспорт" />
    <v-text-field v-model="guest.lastName" label="Фамилия" />
    <v-text-field v-model="guest.firstName" label="Имя" />
    <v-text-field v-model="guest.middleName" label="Отчество" />
    <v-text-field v-model="guest.residenceCity" label="Город проживания" />
    <v-text-field v-model="guest.departureCity" label="Город, из которого приехал" />
    <v-select v-model="guest.roomId" :items="rooms" item-title="number" item-value="id" label="Номер" />
    <v-text-field v-model="guest.checkIn" label="Дата заезда" type="date" />
    <v-btn type="submit">Заселить</v-btn>
  </v-form>

  <h3>Выезд</h3>
  <v-form @submit.prevent="checkout">
    <v-select v-model="stayId" :items="stays" item-title="fullName" item-value="id" label="Гость" />
    <v-text-field v-model="checkoutDate" label="Дата выезда" type="date" />
    <v-btn type="submit" :disabled="!stayId || !checkoutDate">Выселить</v-btn>
  </v-form>
  <GuestOverlap :token="props.token" :guests="guests" />
</template>