<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../session.js'
import { list, report, hotel, money, useRequest } from '../hotel.js'
import RequestNotice from '../components/RequestNotice.vue'

const rooms = ref([]),
  floors = ref([]),
  types = ref([]),
  availability = ref(null)
const freeBeds = computed(() =>
  Object.fromEntries((availability.value?.rooms ?? []).map((r) => [r.id, r.free_beds])),
)
const editId = ref(null),
  form = ref(null),
  rateType = ref(''),
  rate = ref('')
const { state, run } = useRequest()
async function load() {
  const [stock, levels, categories, available] = await Promise.all([
    list('rooms'),
    list('floors'),
    list('room-types'),
    report('free-rooms'),
  ])
  rooms.value = stock
  floors.value = levels
  types.value = categories
  availability.value = available
}
function edit(room) {
  editId.value = room?.id ?? null
  form.value = {
    number: room?.number ?? '',
    phone: room?.phone ?? '',
    floor: room?.floor ?? '',
    room_type_id: room?.room_type.id ?? '',
  }
}
function save() {
  run(async () => {
    if (editId.value) await api.patch(hotel('rooms/' + editId.value), form.value)
    else await api.post(hotel('rooms'), form.value)
    form.value = null
    await load()
  }, 'Номер сохранён.')
}
function saveRate() {
  run(async () => {
    await api.patch(hotel('room-types/' + rateType.value), { daily_rate: rate.value })
    await load()
  }, 'Тариф сохранён.')
}
onMounted(() => run(load))
</script>
<template>
  <h1>Номерной фонд</h1>
  <RequestNotice :state="state" />
  <p v-if="availability" class="metric">
    Полностью свободных номеров
    <strong>{{ availability.free_rooms_count }}</strong>
    · Свободных мест
    <strong>{{ availability.free_beds_count }}</strong>
  </p>
  <button class="primary" @click="edit(null)">Добавить номер</button>
  <div class="scroll">
    <table>
      <thead>
        <tr>
          <th>Номер</th>
          <th>Этаж</th>
          <th>Телефон</th>
          <th>Тип</th>
          <th>Мест</th>
          <th>Свободно</th>
          <th>За гостя в сутки</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in rooms" :key="r.id">
          <th>{{ r.number }}</th>
          <td>{{ r.floor_number }}</td>
          <td>{{ r.phone }}</td>
          <td>{{ r.room_type.title }}</td>
          <td>{{ r.room_type.capacity }}</td>
          <td>
            {{ freeBeds[r.id] }}
            <small v-if="freeBeds[r.id] === r.room_type.capacity">· весь номер</small>
          </td>
          <td>{{ money(r.room_type.daily_rate) }}</td>
          <td>
            <button class="link" :aria-label="'Изменить номер ' + r.number" @click="edit(r)">
              Изменить
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
  <p v-if="availability && !rooms.length">Номеров пока нет.</p>
  <section v-if="form">
    <h2>{{ editId ? 'Изменение номера' : 'Новый номер' }}</h2>
    <form class="fields" @submit.prevent="save">
      <label>
        Номер
        <input v-model.trim="form.number" required maxlength="20" />
      </label>
      <label>
        Телефон
        <input v-model.trim="form.phone" required maxlength="40" />
      </label>
      <label>
        Этаж
        <select aria-label="Этаж" v-model="form.floor" required>
          <option disabled value="">Выберите этаж</option>
          <option v-for="f in floors" :key="f.id" :value="f.id">{{ f.number }}</option>
        </select>
      </label>
      <label>
        Тип номера
        <select aria-label="Тип номера" v-model="form.room_type_id" required>
          <option disabled value="">Выберите тип</option>
          <option v-for="t in types" :key="t.id" :value="t.id">{{ t.title }}</option>
        </select>
      </label>
      <div class="buttons">
        <button class="primary" :disabled="state.busy">Сохранить номер</button>
        <button type="button" @click="form = null">Отмена</button>
      </div>
    </form>
  </section>
  <details>
    <summary>Изменить тариф</summary>
    <form class="fields" @submit.prevent="saveRate">
      <label>
        Тариф для типа
        <select
          aria-label="Тариф для типа"
          v-model="rateType"
          required
          @change="rate = types.find((t) => t.id === rateType)?.daily_rate"
        >
          <option disabled value="">Выберите тип</option>
          <option v-for="t in types" :key="t.id" :value="t.id">{{ t.title }}</option>
        </select>
      </label>
      <label>
        Рублей за гостя в сутки
        <input v-model="rate" type="number" min="0.01" step="0.01" required />
      </label>
      <button class="primary" :disabled="state.busy">Сохранить тариф</button>
    </form>
  </details>
</template>
