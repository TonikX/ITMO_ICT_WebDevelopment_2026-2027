<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'

const weekdays = [
  'Понедельник',
  'Вторник',
  'Среда',
  'Четверг',
  'Пятница',
  'Суббота',
  'Воскресенье',
]

const day = ref('')
const schedules = ref([])
const loading = ref(true)
const error = ref('')

function timeRange(start, end, fallback) {
  return start && end ? `${start.slice(0, 5)}–${end.slice(0, 5)}` : fallback
}

const scheduleRows = computed(() => {
  const now = new Date()
  const today = [
    now.getFullYear(),
    String(now.getMonth() + 1).padStart(2, '0'),
    String(now.getDate()).padStart(2, '0'),
  ].join('-')

  const rows = schedules.value
      .map((shift) => {
        const weekday = new Date(`${shift.date}T00:00:00Z`).getUTCDay()
        return { ...shift, day: weekdays[(weekday + 6) % 7] }
      })
      .filter((shift) => !day.value || shift.day === day.value)

  const upcoming = rows
      .filter((shift) => shift.date >= today)
      .sort((a, b) => a.date.localeCompare(b.date))

  const past = rows
      .filter((shift) => shift.date < today)
      .sort((a, b) => b.date.localeCompare(a.date))

  return [...upcoming, ...past]
})

onMounted(async () => {
  try {
    schedules.value = await api('/api/schedules/')
  } catch (requestError) {
    error.value = requestError.message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section class="doctors-page">
    <h1>Врачи и расписание</h1>

    <VCard class="doctors-card" color="surface" rounded="xl" elevation="0">
      <label class="day-filter">
        День недели
        <select v-model="day">
          <option value="">Все дни</option>
          <option
              v-for="weekday in weekdays"
              :key="weekday"
              :value="weekday"
          >
            {{ weekday }}
          </option>
        </select>
      </label>

      <p v-if="loading" role="status">Загрузка расписания…</p>
      <p v-else-if="error" role="alert">{{ error }}</p>
      <div v-else-if="scheduleRows.length" class="table-scroll">
        <table>
          <thead>
          <tr>
            <th scope="col">Врач</th>
            <th scope="col">Специальность</th>
            <th scope="col">Дата</th>
            <th scope="col">Часы работы</th>
            <th scope="col">Обеденный перерыв</th>
          </tr>
          </thead>

          <tbody>
          <tr
              v-for="shift in scheduleRows"
              :key="shift.id"
          >
            <td>{{ shift.doctor_name }}</td>
            <td>{{ shift.specialty_name }}</td>
            <td>{{ shift.date.split('-').reverse().join('.') }} · {{ shift.day }}</td>
            <td class="time">
              {{ shift.is_working_day ? timeRange(shift.start_time, shift.end_time, 'Не указаны') : 'Выходной' }}
            </td>
            <td class="time lunch">
              {{ shift.is_working_day ? timeRange(shift.break_start, shift.break_end, 'Не указан') : '—' }}
            </td>
          </tr>
          </tbody>
        </table>
      </div>

      <p v-else>На выбранный день приём врачей не запланирован.</p>
    </VCard>
  </section>
</template>

<style scoped>
.doctors-page {
  width: min(100%, 1200px);
  margin: 0 auto;
  padding: 32px 24px;
}

.doctors-card {
  margin-top: 20px;
  padding: 24px;
  border: 1px solid #30303a;
}

.day-filter {
  display: grid;
  gap: 8px;
  width: min(100%, 240px);
  margin-bottom: 24px;
  color: #a6a6b3;
}

select {
  padding: 10px 12px;
  border: 1px solid #575765;
  border-radius: 8px;
  background: #101014;
  color: #f4f4f7;
  color-scheme: dark;
}

select:focus-visible {
  outline: 2px solid #c4b5fd;
  outline-offset: 2px;
}

.table-scroll {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

th,
td {
  padding: 14px 12px;
  border-bottom: 1px solid #30303a;
  vertical-align: top;
}

th {
  color: #a6a6b3;
}

.time {
  white-space: nowrap;
}

.lunch {
  color: #c4b5fd;
}
</style>