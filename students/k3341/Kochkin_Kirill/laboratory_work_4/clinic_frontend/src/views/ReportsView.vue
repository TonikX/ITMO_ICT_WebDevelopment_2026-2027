<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { api } from '../api'

function dateInputValue(date) {
  return [
    date.getFullYear(),
    String(date.getMonth() + 1).padStart(2, '0'),
    String(date.getDate()).padStart(2, '0'),
  ].join('-')
}

const today = new Date()
const defaultFrom = dateInputValue(new Date(today.getFullYear(), today.getMonth() - 2, 1))
const defaultTo = dateInputValue(new Date(today.getFullYear(), today.getMonth() + 1, 0))
const report = ref('costs')
const dateFrom = ref(defaultFrom)
const dateTo = ref(defaultTo)
const specialty = ref('')
const selectedDoctor = ref('')
const payment = ref('')
const specialties = ref([])
const doctors = ref([])
const reportData = ref(null)
const loading = ref(false)
const filterError = ref('')
const error = ref('')

const availableDoctors = computed(() =>
  doctors.value.filter((doctor) => !specialty.value || doctor.specialty === specialty.value),
)

const invalidPeriod = computed(() =>
  !dateFrom.value || !dateTo.value || dateFrom.value > dateTo.value,
)

const money = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' })

function formatDate(date) {
  return date.slice(0, 10).split('-').reverse().join('.')
}

function resetFilters() {
  dateFrom.value = defaultFrom
  dateTo.value = defaultTo
  specialty.value = ''
  selectedDoctor.value = ''
  payment.value = ''
}

onMounted(async () => {
  try {
    const [specialtyList, doctorList] = await Promise.all([
      api('/api/specialties/'),
      api('/api/doctors/'),
    ])
    specialties.value = specialtyList
    doctors.value = doctorList
  } catch (requestError) {
    filterError.value = requestError.message
  }
})

watch([dateFrom, dateTo, specialty, selectedDoctor, payment], async (_, __, onCleanup) => {
  error.value = ''
  reportData.value = null
  if (invalidPeriod.value) {
    loading.value = false
    return
  }

  const controller = new AbortController()
  onCleanup(() => controller.abort())
  const query = new URLSearchParams({ start_date: dateFrom.value, end_date: dateTo.value })
  if (specialty.value) query.set('specialty_id', specialty.value)
  if (selectedDoctor.value) query.set('doctor_id', selectedDoctor.value)
  if (payment.value) query.set('payment', payment.value)

  loading.value = true
  try {
    reportData.value = await api(`/api/reports/doctors/?${query}`, { signal: controller.signal })
  } catch (requestError) {
    if (!controller.signal.aborted) error.value = requestError.message
  } finally {
    if (!controller.signal.aborted) loading.value = false
  }
}, { immediate: true })

const costReport = computed(() => {
  const dailyTotals = new Map()
  let total = 0

  for (const doctor of reportData.value.doctors) {
    for (const visit of doctor.patients) {
      const date = visit.date.slice(0, 10)
      const key = `${date}|${doctor.doctor_id}`
      const item = dailyTotals.get(key) ?? {
        date,
        doctor: doctor.doctor,
        specialty: doctor.specialty,
        cost: 0,
      }

      const cents = Math.round(Number(visit.total_cost) * 100)
      item.cost += cents
      total += cents
      dailyTotals.set(key, item)
    }
  }

  const rows = [...dailyTotals.values()]
    .sort((a, b) => a.date.localeCompare(b.date) || a.doctor.localeCompare(b.doctor, 'ru'))
    .map((item) => [formatDate(item.date), item.doctor, item.specialty, money.format(item.cost / 100)])

  return {
    columns: ['Дата', 'Врач', 'Специальность', 'Общая стоимость'],
    rows,
    totalLabel: 'Всего за услуги',
    total: total / 100,
  }
})

const doctorsReport = computed(() => {
  const { doctors, clinic_income: total } = reportData.value
  const rows = doctors.flatMap((doctor) =>
    doctor.patients.map((visit) => [
      doctor.doctor,
      doctor.specialty,
      visit.patient,
      formatDate(visit.date),
      visit.diagnosis || '—',
      money.format(visit.total_cost),
      visit.is_paid ? 'Оплачено' : 'Не оплачено',
    ]),
  )

  return {
    columns: ['Врач', 'Специальность', 'Пациент', 'Дата', 'Диагноз', 'Стоимость услуг', 'Оплата'],
    rows,
    income: doctors.filter((doctor) => doctor.appointments_count > 0),
    totalLabel: 'Всего получено за период',
    total,
  }
})

const result = computed(() => {
  if (!reportData.value) return null
  return report.value === 'costs' ? costReport.value : doctorsReport.value
})
</script>

<template>
  <section class="reports-page">
    <h1>Отчёты</h1>

    <VCard class="panel" color="surface" rounded="xl" elevation="0">
      <div class="filters">
        <label class="report-filter">
          Вид отчёта
          <select v-model="report">
            <option value="costs">
              Стоимость лечения по дням и врачам
            </option>
            <option value="doctors">
              Отчёт о работе врачей за период
            </option>
          </select>
        </label>

        <label>
          Дата начала
          <input v-model="dateFrom" type="date" />
        </label>

        <label>
          Дата окончания
          <input v-model="dateTo" type="date" />
        </label>

        <label>
          Специальность
          <select v-model="specialty" @change="selectedDoctor = ''">
            <option value="">Все специальности</option>
            <option
                v-for="item in specialties"
                :key="item.id"
                :value="item.id"
            >
              {{ item.name }}
            </option>
          </select>
        </label>

        <label>
          Врач
          <select v-model="selectedDoctor">
            <option value="">Все врачи</option>
            <option
                v-for="doctor in availableDoctors"
                :key="doctor.id"
                :value="doctor.id"
            >
              {{ doctor.last_name }} {{ doctor.first_name }} {{ doctor.middle_name }}
            </option>
          </select>
        </label>

        <label>
          Оплата
          <select v-model="payment">
            <option value="">Любая</option>
            <option value="paid">Оплачено</option>
            <option value="unpaid">Не оплачено</option>
          </select>
        </label>

        <VBtn
            variant="outlined"
            color="secondary"
            @click="resetFilters"
        >
          Сбросить фильтры
        </VBtn>
      </div>

      <p v-if="filterError" class="error-message" role="alert">{{ filterError }}</p>
      <p v-if="invalidPeriod" class="error-message" role="alert">
        Укажите обе даты. Дата начала должна быть не позже даты окончания.
      </p>

      <p v-else-if="error" class="error-message" role="alert">{{ error }}</p>
      <p v-else-if="loading" role="status">Загрузка отчёта…</p>

      <template v-else-if="result">
        <div v-if="result.rows.length" class="table-scroll">
          <table>
            <thead>
            <tr>
              <th
                  v-for="column in result.columns"
                  :key="column"
                  scope="col"
              >
                {{ column }}
              </th>
            </tr>
            </thead>

            <tbody>
            <tr v-for="(row, index) in result.rows" :key="index">
              <td v-for="(cell, cellIndex) in row" :key="cellIndex">
                {{ cell }}
              </td>
            </tr>
            </tbody>
          </table>
        </div>

        <p v-else>По выбранным условиям приёмов нет.</p>

        <div
            v-if="result.income && result.income.length"
            class="income"
        >
          <h2>Получено по каждому врачу</h2>

          <p v-for="doctor in result.income" :key="doctor.doctor_id">
            {{ doctor.doctor }} — <strong>{{ money.format(doctor.total_income) }}</strong>
          </p>
        </div>

        <p class="report-total">
          {{ result.totalLabel }} —
          <strong>{{ money.format(result.total) }}</strong>
        </p>
      </template>
    </VCard>
  </section>
</template>

<style scoped>
.reports-page {
  width: min(100%, 1300px);
  margin: 0 auto;
  padding: 32px 24px;
}

.panel {
  margin-top: 20px;
  padding: 24px;
  border: 1px solid #30303a;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  gap: 16px;
  margin-bottom: 24px;
}

label {
  display: grid;
  gap: 8px;
  max-width: 100%;
  color: #a6a6b3;
}

.report-filter {
  width: 100%;
}

select,
input {
  max-width: 100%;
  min-height: 44px;
  padding: 10px 12px;
  border: 1px solid #575765;
  border-radius: 8px;
  background: #101014;
  color: #f4f4f7;
  color-scheme: dark;
}

select:focus-visible,
input:focus-visible {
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

.income {
  margin-top: 20px;
}

.income h2 {
  margin-bottom: 8px;
  font-size: 18px;
}

.report-total {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #30303a;
  font-size: 18px;
}

.income strong,
.report-total strong {
  color: #c4b5fd;
}

.error-message {
  color: #fda4af;
}
</style>