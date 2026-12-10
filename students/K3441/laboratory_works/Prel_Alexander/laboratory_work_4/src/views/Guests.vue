<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../session.js'
import { hotel, list, report, nameOf, moment, useRequest } from '../hotel.js'
import RequestNotice from '../components/RequestNotice.vue'
import GuestQueries from '../components/GuestQueries.vue'

const clients = ref([]),
  rooms = ref([]),
  free = ref([]),
  selected = ref(''),
  form = ref(null)
const room = ref(''),
  arrival = ref(''),
  departure = ref('')
const guest = computed(() => clients.value.find((c) => c.id === selected.value))
const active = computed(() => guest.value?.stays.find((s) => !s.check_out))
const fields = {
  last_name: 'Фамилия',
  first_name: 'Имя',
  patronymic: 'Отчество',
  passport_number: 'Номер паспорта',
  city: 'Город',
  home_address: 'Домашний адрес',
}
const { state, run } = useRequest()
async function load() {
  const [people, stock, available] = await Promise.all([
    list('clients'),
    list('rooms'),
    report('free-rooms'),
  ])
  clients.value = people
  rooms.value = stock
  free.value = available.rooms.filter((r) => r.free_beds > 0)
  if (!selected.value && people.length) selected.value = people[0].id
}
function resetSelection() {
  form.value = null
  room.value = arrival.value = departure.value = ''
}
function edit(person) {
  form.value = Object.fromEntries(Object.keys(fields).map((k) => [k, person?.[k] ?? '']))
  form.value.id = person?.id
}
function save() {
  run(async () => {
    const { id, ...data } = form.value
    const saved = id
      ? await api.patch(hotel('clients/' + id), data)
      : await api.post(hotel('clients'), data)
    selected.value = saved.data.id
    form.value = null
    room.value = arrival.value = departure.value = ''
    await load()
  }, 'Карточка сохранена.')
}
function stay(checkout) {
  run(
    async () => {
      if (checkout) {
        await api.post(
          hotel('stays/' + active.value.id + '/checkout'),
          departure.value ? { check_out: departure.value + ':00+03:00' } : {},
        )
      } else {
        const data = { client: selected.value, room: room.value }
        if (arrival.value) data.check_in = arrival.value + ':00+03:00'
        await api.post(hotel('stays'), data)
      }
      room.value = arrival.value = departure.value = ''
      await load()
    },
    checkout ? 'Выезд оформлен.' : 'Гость заселён.',
  )
}
onMounted(() => run(load))
</script>
<template>
  <h1>Гости и проживания</h1>
  <RequestNotice :state="state" />
  <div class="buttons">
    <label>
      Карточка гостя
      <select aria-label="Карточка гостя" v-model="selected" @change="resetSelection">
        <option v-for="c in clients" :key="c.id" :value="c.id">
          {{ nameOf(c) }} · {{ c.passport_number }}
        </option>
      </select>
    </label>
    <button class="secondary" @click="edit(null)">Добавить гостя</button>
  </div>
  <form v-if="form" class="fields" @submit.prevent="save">
    <label v-for="(label, key) in fields" :key="key">
      {{ label }}
      <input v-model.trim="form[key]" :required="key !== 'patronymic'" />
    </label>
    <div class="buttons">
      <button class="primary" :disabled="state.busy">Сохранить карточку</button>
      <button type="button" @click="form = null">Отмена</button>
    </div>
  </form>
  <template v-else-if="guest">
    <section>
      <h2>{{ nameOf(guest) }}</h2>
      <p>Паспорт {{ guest.passport_number }} · {{ guest.city }}, {{ guest.home_address }}</p>
      <button class="link" @click="edit(guest)">Изменить карточку</button>
    </section>
    <h2>Проживания</h2>
    <div v-if="guest.stays.length" class="scroll">
      <table>
        <thead>
          <tr>
            <th>Номер</th>
            <th>Заезд (МСК)</th>
            <th>Выезд (МСК)</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in guest.stays" :key="s.id">
            <td>{{ s.room_number }}</td>
            <td>{{ moment(s.check_in) }}</td>
            <td>{{ s.check_out ? moment(s.check_out) : 'Проживает' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else>Проживаний пока нет.</p>
    <form v-if="active" class="fields" @submit.prevent="stay(true)">
      <label>
        Время выезда (МСК, по умолчанию сейчас)
        <input v-model="departure" type="datetime-local" />
      </label>
      <button class="primary" :disabled="state.busy">Оформить выезд</button>
    </form>
    <form v-else-if="free.length" class="fields" @submit.prevent="stay(false)">
      <label>
        Номер для заселения
        <select aria-label="Номер для заселения" v-model="room" required>
          <option disabled value="">Выберите номер</option>
          <option v-for="r in free" :key="r.id" :value="r.id">
            {{ r.number }} · свободно мест: {{ r.free_beds }}
          </option>
        </select>
      </label>
      <label>
        Время заезда (МСК, по умолчанию сейчас)
        <input v-model="arrival" type="datetime-local" />
      </label>
      <button class="primary" :disabled="state.busy">Заселить</button>
    </form>
    <p v-else>Свободных мест нет.</p>
  </template>
  <p v-else-if="!state.busy">Карточек гостей пока нет.</p>
  <GuestQueries :rooms="rooms" :clients="clients" />
</template>
