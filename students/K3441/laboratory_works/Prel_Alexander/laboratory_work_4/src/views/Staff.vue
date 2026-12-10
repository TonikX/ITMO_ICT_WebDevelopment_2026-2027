<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../session.js'
import { hotel, list, report, nameOf, hotelDay, useRequest } from '../hotel.js'
import RequestNotice from '../components/RequestNotice.vue'

const employees = ref([]),
  floors = ref([]),
  clients = ref([]),
  selected = ref('')
const person = computed(() => employees.value.find((e) => e.id === selected.value))
const hire = ref(null),
  dismissal = ref(''),
  schedule = ref(null)
const guest = ref(''),
  day = ref(hotelDay()),
  cleaners = ref(null)
const days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
const { state, run } = useRequest()
async function load() {
  const [staff, levels, guests] = await Promise.all([list('employees'), list('floors'), list('clients')])
  employees.value = staff
  floors.value = levels
  clients.value = guests
  if (!selected.value && staff.length) selected.value = staff[0].id
}
function reset() {
  schedule.value = hire.value = cleaners.value = null
  dismissal.value = ''
}
function hireEmployee() {
  run(async () => {
    const { data } = await api.post(hotel('employees'), hire.value)
    selected.value = data.id
    reset()
    await load()
  }, 'Сотрудник принят.')
}
function dismiss() {
  run(async () => {
    await api.post(hotel('employees/' + selected.value + '/dismiss'), { dismissed_on: dismissal.value })
    reset()
    await load()
  }, 'Увольнение оформлено.')
}
function editSchedule(s) {
  schedule.value = {
    id: s?.id,
    floor: s?.floor ?? '',
    weekday: s?.weekday ?? 0,
    effective_from: hotelDay(),
  }
}
function saveSchedule() {
  run(async () => {
    const { id, ...data } = schedule.value
    if (id) await api.post(hotel('schedules/' + id + '/reschedule'), data)
    else await api.post(hotel('schedules'), { ...data, employee: selected.value })
    reset()
    await load()
  }, 'Расписание сохранено.')
}
function findCleaners() {
  run(async () => {
    cleaners.value = null
    const weekday = (new Date(day.value + 'T00:00:00Z').getUTCDay() + 6) % 7
    cleaners.value = await report('cleaners', { client: guest.value, weekday, on_date: day.value })
  })
}
onMounted(() => run(load))
</script>
<template>
  <h1>Сотрудники и уборка</h1>
  <RequestNotice :state="state" />
  <div class="buttons">
    <label>
      Сотрудник
      <select aria-label="Сотрудник" v-model="selected" @change="reset">
        <option v-for="e in employees" :key="e.id" :value="e.id">{{ nameOf(e) }}</option>
      </select>
    </label>
    <button
      class="secondary"
      @click="hire = { last_name: '', first_name: '', patronymic: '', hired_on: hotelDay() }"
    >
      Принять сотрудника
    </button>
  </div>
  <form v-if="hire" class="fields" @submit.prevent="hireEmployee">
    <label>
      Фамилия
      <input v-model.trim="hire.last_name" required />
    </label>
    <label>
      Имя
      <input v-model.trim="hire.first_name" required />
    </label>
    <label>
      Отчество
      <input v-model.trim="hire.patronymic" />
    </label>
    <label>
      Дата приёма
      <input v-model="hire.hired_on" type="date" :max="hotelDay()" required />
    </label>
    <div class="buttons">
      <button class="primary" :disabled="state.busy">Оформить приём</button>
      <button type="button" @click="hire = null">Отмена</button>
    </div>
  </form>
  <section v-if="person">
    <h2>{{ nameOf(person) }}</h2>
    <p>
      Дата приёма {{ person.hired_on }}
      <span v-if="person.dismissed_on">· Дата увольнения {{ person.dismissed_on }}</span>
    </p>
    <details v-if="!person.dismissed_on">
      <summary>Уволить сотрудника</summary>
      <form class="fields" @submit.prevent="dismiss">
        <label>
          Дата увольнения
          <input v-model="dismissal" type="date" :max="hotelDay()" required />
        </label>
        <button class="secondary" :disabled="state.busy">Оформить увольнение</button>
      </form>
    </details>
    <h2>Расписание уборки</h2>
    <div v-if="person.schedules.length" class="scroll">
      <table>
        <thead>
          <tr>
            <th>День</th>
            <th>Этаж</th>
            <th>С даты</th>
            <th>До даты (исключая)</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in person.schedules" :key="s.id">
            <td>{{ days[s.weekday] }}</td>
            <td>{{ s.floor_number }}</td>
            <td>{{ s.effective_from }}</td>
            <td>{{ s.effective_to || 'Бессрочно' }}</td>
            <td>
              <button
                v-if="!person.dismissed_on && (!s.effective_to || s.effective_to > hotelDay())"
                class="link"
                @click="editSchedule(s)"
              >
                Изменить
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else>Назначений пока нет.</p>
    <button v-if="!person.dismissed_on" class="secondary" @click="editSchedule(null)">
      Добавить назначение
    </button>
    <form v-if="schedule" class="fields" @submit.prevent="saveSchedule">
      <label>
        Этаж
        <select aria-label="Этаж" v-model="schedule.floor" required>
          <option disabled value="">Выберите этаж</option>
          <option v-for="f in floors" :key="f.id" :value="f.id">{{ f.number }}</option>
        </select>
      </label>
      <label>
        День недели
        <select aria-label="День недели" v-model="schedule.weekday">
          <option v-for="(d, i) in days" :key="d" :value="i">{{ d }}</option>
        </select>
      </label>
      <label>
        Действует с
        <input v-model="schedule.effective_from" type="date" required />
      </label>
      <div class="buttons">
        <button class="primary" :disabled="state.busy">Сохранить назначение</button>
        <button type="button" @click="schedule = null">Отмена</button>
      </div>
    </form>
  </section>
  <p v-else-if="!state.busy">Сотрудников пока нет.</p>
  <section>
    <h2>Кто назначен на уборку</h2>
    <form class="fields" @submit.prevent="findCleaners" @input="cleaners = null">
      <label>
        Гость
        <select aria-label="Гость" v-model="guest" required>
          <option disabled value="">Выберите гостя</option>
          <option v-for="c in clients" :key="c.id" :value="c.id">{{ nameOf(c) }}</option>
        </select>
      </label>
      <label>
        Дата уборки
        <input v-model="day" type="date" :max="hotelDay()" required />
      </label>
      <button class="primary" :disabled="state.busy">Найти по расписанию</button>
    </form>
    <template v-if="cleaners">
      <p v-if="!cleaners.results.length">В этот день гость не проживал в гостинице.</p>
      <p v-for="r in cleaners.results" :key="r.stay">
        Номер {{ r.room }} ·
        {{ r.schedules.map((s) => s.employee_name).join(', ') || 'На этот день никто не назначен' }}
      </p>
    </template>
  </section>
</template>
